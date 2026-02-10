import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
from nav_msgs.msg import Odometry
from geometry_msgs.msg import PoseStamped
import threading
from flask import Flask, render_template, jsonify
import json
import time

app = Flask(__name__)
node = None
latest_odom = {}
latest_status = "Unknown"

class DashboardNode(Node):
    def __init__(self):
        super().__init__('dashboard_node')
        self.odom_sub = self.create_subscription(Odometry, 'odom_world', self.odom_cb, 10)
        self.status_sub = self.create_subscription(Bool, 'planning/finish', self.status_cb, 10)
        self.get_logger().info("Dashboard Node Initialized")

    def odom_cb(self, msg):
        global latest_odom
        latest_odom = {
            'x': msg.pose.pose.position.x,
            'y': msg.pose.pose.position.y,
            'z': msg.pose.pose.position.z
        }

    def status_cb(self, msg):
        global latest_status
        if msg.data:
            latest_status = "Reached Goal"
        else:
            latest_status = "Planning"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    return jsonify({
        'odom': latest_odom,
        'status': latest_status
    })

def run_flask():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

def main(args=None):
    global node
    rclpy.init(args=args)
    node = DashboardNode()
    
    # Start Flask in a separate thread
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.start()
    
    # Spin ROS node
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
        
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
