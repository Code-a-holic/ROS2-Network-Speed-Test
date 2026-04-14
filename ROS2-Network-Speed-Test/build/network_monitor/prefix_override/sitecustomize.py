import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/shraveen/Desktop/robotics/course3_ws/install/network_monitor'
