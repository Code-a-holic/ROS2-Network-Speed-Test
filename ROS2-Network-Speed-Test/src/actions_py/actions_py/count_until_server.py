#!/usr/bin/env python3
import rclpy
import time
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse
from rclpy.action.server import ServerGoalHandle
from actions_pkg.action import CountUntil

class CountUntilServerNode(Node):
    def __init__(self):
        super().__init__("count_until_server")
        self.count_until_server = ActionServer(self, CountUntil, "count_until", goal_callback=self.goal_callback, execute_callback=self.execute_callback)
        self.get_logger().info("Action server has been started.")
    
    def goal_callback(self, goal_request: CountUntil.Goal):
        self.get_logger().info(f"Received goal request with target number: {goal_request.target_number}")
        if goal_request.target_number <= 1:
            self.get_logger().info(f"Rejecting goal request with target number: {goal_request.target_number}")
            return GoalResponse.REJECT
        self.get_logger().info(f"Accepting goal request with target number: {goal_request.target_number}")
        return GoalResponse.ACCEPT
    


    def execute_callback(self, goal_handle: ServerGoalHandle):
        target_number = goal_handle.request.target_number
        period = goal_handle.request.period

        self.get_logger().info("Executing goal...")
        counter = 0
        for i in range(target_number):
            counter += 1
            self.get_logger().info(f"Counter: {counter}")
            time.sleep(period)
        
        #once task is done set the goal to final state
        goal_handle.succeed()

        #and send the result
        result = CountUntil.Result()
        result.reached_number = counter
        return result

def main(args=None):
    rclpy.init(args=args)
    node = CountUntilServerNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()