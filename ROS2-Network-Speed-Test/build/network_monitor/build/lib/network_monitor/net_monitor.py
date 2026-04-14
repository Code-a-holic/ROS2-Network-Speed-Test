import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray, String
import subprocess
import time
from datetime import datetime

class NetworkMonitor(Node):
    def __init__(self):
        super().__init__('network_monitor')

        # Initialize publishers and subscribers
        self.ping_publisher_ = self.create_publisher(String, '/network/status', 10) # ping_publisher has no subscriber use echo
        self.packet_pitcher  = self.create_publisher(Float64MultiArray, '/network/throw', 10) #throws data of size 10MB
        self.packet_catcher  = self.create_subscription(Float64MultiArray, '/network/catch',  self.catch_packet, 10) #to receive the previously thrown data

        self.timer = self.create_timer(1.0, self.check_network) # Check ping every one second
        self.timer2 = self.create_timer(2.0, self.throw_packet) # Throw packet every two seconds for app level speed test

        self.get_logger().info("Network Monitor Node Started")

        # Initialize variables
        self.bssid = "Unknown"
        self.ssid = "Unknown"
        self.is_connected = True
        self.disconnect_time = 0.0
        self.previous_bssid = "Unknown"
        self.previous_ssid = "Unknown"
        self.packet_throw_time = 0.0
        self.packet_catch_time = 0.0

    def throw_packet(self):
        msg = Float64MultiArray()
        # Create a "Fat" payload (e.g., 1000 floats simulates a small sensor payload)
        msg.data = [time.time()] * 1000
        self.packet_throw_time = time.time()
        self.packet_pitcher.publish(msg)

    def catch_packet(self, return_msg):
        self.data_size = (len(return_msg.data) * 8) * 2
        self.packet_catch_time = time.time()
        self.time_interval = self.packet_catch_time - self.packet_throw_time
        self.bytes_per_second = self.data_size / self.time_interval
        self.mb_per_second = self.bytes_per_second / (1024 * 1024)
        self.get_logger().info(f"Network Speed: {self.mb_per_second:.2f} MB/s")
        
    def check_network(self):
        try:
            # Automated capture of current BSSID and Signal
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cmd = "iw dev wlp0s20f3 link" # Replace wlan0 with your interface
            output = subprocess.check_output(cmd, shell=True).decode('utf-8')

            #self.get_logger().info(f"Output: {output}")
            self.signal = 0

            if output != "Output: Not connected":
                for line in output.split('\n'):
                    if "Connected to" in line:
                        self.bssid = line.split()[2]
                    if "SSID" in line:
                        self.ssid = line.split()[1]
                    if "signal:" in line:
                        self.signal = int(line.split()[1])
                
            else:
                self.signal = 0

            if self.signal == 0:
                msg_data = f"[{timestamp}]: Connection lost. Last connected to SSID: {self.ssid} || BSSID: {self.bssid}"
                if self.is_connected:
                    self.disconnect_time = time.time()
                    self.is_connected = False
                    self.previous_bssid = self.bssid
                    self.previous_ssid = self.ssid

            else:
                msg_data = f"[{timestamp}]: Connected to SSID: {self.ssid} || Ping: {self.signal} || BSSID: {self.bssid}"
                if self.is_connected == False:
                    self.connect_time = time.time()
                    self.is_connected = True
                    self.offline_time = round((self.connect_time - self.disconnect_time), 2)
                    minutes, seconds = divmod(self.offline_time, 60)
                    if minutes > 0:
                        self.get_logger().warn(f"|| Disconnection Duration: {int(minutes)}m {seconds:.2f}s")
                    else:
                        self.get_logger().warn(f"|| Disconnection Duration: {seconds:.2f}s")
                    self.get_logger().warn(f"|| Previously connected - SSID: {self.previous_ssid} || BSSID: {self.previous_bssid}")
                    self.get_logger().warn(f"|| Current SSID: {self.ssid} || BSSID: {self.bssid}")

            # Logic for Warnings and Errors
            
            if self.signal == 0:
                self.get_logger().error(f"DISCONNECTED from AP! Last seen: {self.ssid} ||| {self.bssid} ||| Disconnect Time: {datetime.fromtimestamp(self.disconnect_time)}")
            elif self.signal <= -75:
                self.get_logger().warn(f"WEAK SIGNAL ({self.signal}dBm) on AP: {self.ssid}")
            elif self.signal > -75 and self.signal <= -50:
                self.get_logger().warn(f"FAIR SIGNAL ({self.signal}dBm) on AP: {self.ssid}")
            else:
                self.get_logger().warn(f"STRONG SIGNAL ({self.signal}dBm) on AP: {self.ssid}")
            
            # Publish to topic
            msg = String()
            msg.data = msg_data
            self.ping_publisher_.publish(msg)

        except Exception as e:
            self.get_logger().error(f"Failed to fetch network data: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = NetworkMonitor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()