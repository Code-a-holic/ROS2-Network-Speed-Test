#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.action.client import ClientGoalHandle, GoalStatus
from actions_pkg.action import CountUntil

class CountUntilClientNode(Node):
    def __init__(self):
        super().__init__("CountUntilClientNode")
        self.count_until_client = ActionClient(self, CountUntil, "count_until")
    
    def send_goal(self, target_number, period):
        #wait for server
        self.count_until_client.wait_for_server()

        #create a goal
        goal = CountUntil.Goal()
        goal.target_number = target_number
        goal.period = period

        #send the goal
        self.get_logger().info("Sending goal...")
        goal_handle = self.count_until_client.send_goal_async(goal)
        goal_handle.add_done_callback(self.goal_response_callback)
    
    def goal_response_callback(self, future):
        self.get_logger().info("Getting Response...")
        self.goal_handle:ClientGoalHandle = future.result()
        if self.goal_handle.accepted:
            self.get_logger().info("Goal accepted")
            self.goal_handle.get_result_async().add_done_callback(self.goal_result_callback)
        else:
            self.get_logger().info("Goal rejected")
    
    def goal_result_callback(self, future):
        goal_status = future.result().status
        if goal_status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info("Goal succeeded")
            self.get_logger().info("Reading result...")
            result = future.result().result
            self.get_logger().info(f"Result: {result.reached_number}")  
        elif goal_status == GoalStatus.STATUS_ABORTED:
            self.get_logger().info("Goal aborted")

            

def main(args=None):
    rclpy.init(args=args)
    node = CountUntilClientNode() 
    node.send_goal(10, 1.0)
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()