import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
import numpy as np
import time
from enum import Enum
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from std_msgs.msg import Bool, Empty
# Assuming traj_utils is available. If not, this will fail at runtime until built.
from traj_utils.msg import PolyTraj, DataDisp

from ego_planner_py.planner_manager import EGOPlannerManager
from ego_planner_py.quantum_rl_agent import QuantumRLAgent

class FSM_EXEC_STATE(Enum):
    INIT = 0
    WAIT_TARGET = 1
    GEN_NEW_TRAJ = 2
    REPLAN_TRAJ = 3
    EXEC_TRAJ = 4
    EMERGENCY_STOP = 5
    SEQUENTIAL_START = 6

class TARGET_TYPE(Enum):
    MANUAL_TARGET = 1
    PRESET_TARGET = 2
    SWARM_MANUAL_TARGET = 3

class EGOReplanFSM(Node):
    def __init__(self):
        super().__init__('ego_replan_fsm')
        
        self.planner_manager_ = EGOPlannerManager()
        self.quantum_agent_ = QuantumRLAgent(state_dim=6, action_dim=3) # pos and vel (3+3) -> adjustment (3)
        self.visualization_ = None # Placeholder
        
        # State variables
        self.exec_state_ = FSM_EXEC_STATE.INIT
        self.continuously_called_times_ = 0
        self.have_trigger_ = False
        self.have_target_ = False
        self.have_odom_ = False
        self.have_new_target_ = False
        self.have_recv_pre_agent_ = False
        self.have_local_traj_ = False
        self.flag_escape_emergency_ = True
        self.flag_relan_astar_ = False
        
        self.odom_pos_ = np.zeros(3)
        self.odom_vel_ = np.zeros(3)
        self.start_pt_ = np.zeros(3)
        self.start_vel_ = np.zeros(3)
        self.start_acc_ = np.zeros(3)
        self.end_pt_ = np.zeros(3)
        self.local_target_pt_ = np.zeros(3)
        self.local_target_vel_ = np.zeros(3)
        
        self.init_params()
        
        # Initialize PlannerManager
        # self.planner_manager_.initPlanModules(self, self.visualization_)
        
        # Publishers and Subscribers
        self.init_ros_interfaces()
        
        # Timers
        self.exec_timer_ = self.create_timer(0.01, self.execFSMCallback) # 10ms
        self.safety_timer_ = self.create_timer(0.05, self.checkCollisionCallback) # 50ms
        
        self.get_logger().info("EGOReplanFSM Initialized")

    def init_params(self):
        self.target_type_ = self.declare_parameter("fsm/flight_type", -1).value
        self.replan_thresh_ = self.declare_parameter("fsm/thresh_replan_time", -1.0).value
        self.no_replan_thresh_ = self.declare_parameter("fsm/thresh_no_replan_meter", -1.0).value
        self.planning_horizen_ = self.declare_parameter("fsm/planning_horizon", -1.0).value
        self.planning_horizen_time_ = self.declare_parameter("fsm/planning_horizen_time", -1.0).value
        self.emergency_time_ = self.declare_parameter("fsm/emergency_time", 1.0).value
        self.flag_realworld_experiment_ = self.declare_parameter("fsm/realworld_experiment", False).value
        self.enable_fail_safe_ = self.declare_parameter("fsm/fail_safe", True).value
        self.replan_trajectory_time_ = self.declare_parameter("fsm/replan_trajectory_time", 0.0).value
        
        self.have_trigger_ = not self.flag_realworld_experiment_
        
        self.planner_manager_.pp_.drone_id = self.declare_parameter("drone_id", -1).value # Add drone_id param

    def init_ros_interfaces(self):
        self.odom_sub_ = self.create_subscription(
            Odometry, "odom_world", self.odometryCallback, 1)
            
        self.poly_traj_pub_ = self.create_publisher(PolyTraj, "planning/trajectory", 10)
        self.data_disp_pub_ = self.create_publisher(DataDisp, "planning/data_display", 100)
        self.start_pub_ = self.create_publisher(Bool, "planning/start", 1)
        self.reached_pub_ = self.create_publisher(Bool, "planning/finish", 1)
        
        if self.target_type_ == TARGET_TYPE.MANUAL_TARGET.value:
            self.waypoint_sub_ = self.create_subscription(
                PoseStamped, "/goal", self.waypointCallback, 1)
        elif self.target_type_ == TARGET_TYPE.PRESET_TARGET.value:
            self.trigger_sub_ = self.create_subscription(
                PoseStamped, "/traj_start_trigger", self.triggerCallback, 1)
            # Logic for preset target waiting would go here or in a loop
            pass 
        elif self.target_type_ == TARGET_TYPE.SWARM_MANUAL_TARGET.value:
            self.central_goal_sub_ = self.create_subscription(
                PoseStamped, "/move_base_simple/goal", self.formationWaypointCallback, 1)

    def changeFSMExecState(self, new_state, pos_call):
        if new_state == self.exec_state_:
            self.continuously_called_times_ += 1
        else:
            self.continuously_called_times_ = 1
            
        state_str = ["INIT", "WAIT_TARGET", "GEN_NEW_TRAJ", "REPLAN_TRAJ", "EXEC_TRAJ", "EMERGENCY_STOP", "SEQUENTIAL_START"]
        self.get_logger().info(f"[{pos_call}]: from {state_str[self.exec_state_.value]} to {state_str[new_state.value]}")
        self.exec_state_ = new_state

    def execFSMCallback(self):
        # self.exec_timer_.cancel() # Avoid blockage? In Python callback is usually single threaded unless ReentrantCallbackGroup
        
        if self.exec_state_ == FSM_EXEC_STATE.INIT:
            if not self.have_odom_:
                return
            self.changeFSMExecState(FSM_EXEC_STATE.WAIT_TARGET, "FSM")
            
        elif self.exec_state_ == FSM_EXEC_STATE.WAIT_TARGET:
            if not self.have_target_:
                return
            else:
                self.changeFSMExecState(FSM_EXEC_STATE.SEQUENTIAL_START, "FSM")
                
        elif self.exec_state_ == FSM_EXEC_STATE.SEQUENTIAL_START:
            # Swarm start logic simplified
            if self.planner_manager_.pp_.drone_id <= 0 or self.have_recv_pre_agent_:
                success = self.planFromGlobalTraj(1)
                if success:
                    self.changeFSMExecState(FSM_EXEC_STATE.EXEC_TRAJ, "FSM")
                else:
                    self.get_logger().error("Failed to generate the first trajectory!!!")
                    self.changeFSMExecState(FSM_EXEC_STATE.SEQUENTIAL_START, "FSM")

        elif self.exec_state_ == FSM_EXEC_STATE.GEN_NEW_TRAJ:
            success = self.planFromGlobalTraj(1)
            if success:
                self.changeFSMExecState(FSM_EXEC_STATE.EXEC_TRAJ, "FSM")
                self.flag_escape_emergency_ = True
            else:
                self.have_target_ = False
                self.changeFSMExecState(FSM_EXEC_STATE.WAIT_TARGET, "FSM")

        elif self.exec_state_ == FSM_EXEC_STATE.REPLAN_TRAJ:
            # Quantum Reinforcement Learning interaction
            state = np.concatenate([self.odom_pos_, self.odom_vel_])
            q_adjustment, _ = self.quantum_agent_.get_action(state)
            self.get_logger().info(f"Quantum Adjustment: {q_adjustment}")
            
            # Apply quantum adjustment to the end point for dynamic formation optimization
            self.end_pt_ += q_adjustment * 0.1 

            if self.flag_relan_astar_:
                success = self.planFromLocalTraj(True, False)
            else:
                success = self.planFromLocalTraj(False, True)
                
            if success:
                self.flag_relan_astar_ = False
                self.changeFSMExecState(FSM_EXEC_STATE.EXEC_TRAJ, "FSM")
            else:
                self.flag_relan_astar_ = True
                self.changeFSMExecState(FSM_EXEC_STATE.REPLAN_TRAJ, "FSM")

        elif self.exec_state_ == FSM_EXEC_STATE.EXEC_TRAJ:
            info = self.planner_manager_.traj_.local_traj
            t_cur = (self.get_clock().now().nanoseconds - info.start_time * 1e9) / 1e9
            
            # Replan logic ... 
            # Simplified for now
            if t_cur > info.duration:
                 self.have_target_ = False
                 self.changeFSMExecState(FSM_EXEC_STATE.WAIT_TARGET, "FSM")
                 self.reached_pub_.publish(Bool(data=True))

        elif self.exec_state_ == FSM_EXEC_STATE.EMERGENCY_STOP:
            # Emergency stop logic
            pass

    def checkCollisionCallback(self):
        # Collision checking logic
        pass

    def odometryCallback(self, msg):
        self.odom_pos_[0] = msg.pose.pose.position.x
        self.odom_pos_[1] = msg.pose.pose.position.y
        self.odom_pos_[2] = msg.pose.pose.position.z
        self.odom_vel_[0] = msg.twist.twist.linear.x
        self.odom_vel_[1] = msg.twist.twist.linear.y
        self.odom_vel_[2] = msg.twist.twist.linear.z
        self.have_odom_ = True

    def waypointCallback(self, msg):
        if msg.pose.position.z < -0.1:
            return
        
        self.get_logger().info("Triggered!")
        self.end_pt_ = np.array([msg.pose.position.x, msg.pose.position.y, 1.0])
        
        # Plan global trajectory
        # success = self.planner_manager_.planGlobalTrajWaypoints(
        #     self.odom_pos_, self.odom_vel_, np.zeros(3), [self.end_pt_], np.zeros(3), np.zeros(3))
        # For now just set success true
        success = True 
        
        if success:
            self.have_target_ = True
            self.have_new_target_ = True
            if self.exec_state_ == FSM_EXEC_STATE.WAIT_TARGET:
                self.changeFSMExecState(FSM_EXEC_STATE.GEN_NEW_TRAJ, "TRIG")
            elif self.exec_state_ == FSM_EXEC_STATE.EXEC_TRAJ:
                self.changeFSMExecState(FSM_EXEC_STATE.REPLAN_TRAJ, "TRIG")
        else:
            self.get_logger().error("Unable to generate global trajectory!")

    def planFromGlobalTraj(self, trial_times=1):
        self.start_pt_ = self.odom_pos_
        self.start_vel_ = self.odom_vel_
        self.start_acc_ = np.zeros(3)
        return self.callReboundReplan(True, False, True)

    def planFromLocalTraj(self, flag_use_poly_init, use_formation):
        info = self.planner_manager_.traj_.local_traj
        t_cur = (self.get_clock().now().nanoseconds / 1e9) - info.start_time
        
        # Get start state from current trajectory
        # self.start_pt_ = ...
        # For now use odom
        self.start_pt_ = self.odom_pos_
        self.start_vel_ = self.odom_vel_
        
        return self.callReboundReplan(flag_use_poly_init, False, use_formation)

    def callReboundReplan(self, flag_use_poly_init, flag_randomPolyTraj, use_formation):
        # Call planner manager rebound replan
        traj_start_time = self.get_clock().now().nanoseconds / 1e9
        
        success = self.planner_manager_.reboundReplan(
            self.start_pt_, self.start_vel_, self.start_acc_,
            traj_start_time, self.end_pt_, np.zeros(3),
            flag_use_poly_init, flag_randomPolyTraj, use_formation, self.have_local_traj_)
            
        if success:
            self.polyTraj2ROSMsg()
        
        return success

    def polyTraj2ROSMsg(self):
        msg = PolyTraj()
        msg.drone_id = self.planner_manager_.pp_.drone_id
        msg.traj_id = self.planner_manager_.traj_.local_traj.traj_id
        # msg.start_time = ...
        # Populate msg
        self.poly_traj_pub_.publish(msg)

    # other callbacks ...

def main(args=None):
    rclpy.init(args=args)
    node = EGOReplanFSM()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
