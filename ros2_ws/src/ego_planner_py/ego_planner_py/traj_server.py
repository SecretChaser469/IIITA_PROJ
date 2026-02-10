import rclpy
from rclpy.node import Node
from traj_utils.msg import PolyTraj
from std_msgs.msg import Bool

class TrajServer(Node):
    def __init__(self):
        super().__init__('traj_server')
        self.drone_id = self.declare_parameter('drone_id', 0).value
        
        self.sub_traj = self.create_subscription(
            PolyTraj, 'planning/trajectory', self.traj_cb, 10
        )
        self.pub_cmd = self.create_publisher(PolyTraj, 'position_cmd', 10) # Mock output
        
        self.get_logger().info("TrajServer Initialized")

    def traj_cb(self, msg):
        # Pass through or process
        # In real code this interpolates trajectory and publishes position commands at high rate
        # For now, we'll just log
        self.get_logger().info(f"Received trajectory for drone {msg.drone_id}")

def main(args=None):
    rclpy.init(args=args)
    node = TrajServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
