import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray

class NetworkFielder(Node):
    def __init__(self):
        super().__init__('network_fielder')
        self.get_logger().info("Network Fielder Node Started")
        self.create_subscription(Float64MultiArray, '/network/throw', self.catch_packet, 10)
        self.catcher = self.create_publisher(Float64MultiArray, '/network/catch', 10)
    
    def catcher_(self, re_send_msg):
        self.catcher.publish(re_send_msg)
        self.get_logger().info("Packet sent back")

    def catch_packet(self, msg):
        self.get_logger().info("Packet received")
        self.catcher_(msg)

def main(args=None):
    rclpy.init(args=args)
    node = NetworkFielder()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()