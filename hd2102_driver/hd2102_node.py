
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Illuminance
import serial


class HD2102Node(Node):

    def __init__(self):
        super().__init__('hd2102_node')

        self.publisher_ = self.create_publisher(Illuminance, 'illuminance', 10)

        self.declare_parameter('port', '/dev/ttyUSB0')
        self.declare_parameter('baudrate', 38400)
        self.declare_parameter('frame_id', 'hd2102_link')

        self.frame_id = self.get_parameter('frame_id').value

        # Configure the serial port
        port = self.get_parameter('port').value
        baudrate = self.get_parameter('baudrate').value
        self.get_logger().info(f'Connecting to [{port}]...')

        try:
            # Set timeout to short enough (0.1 second) not to block ROS2 processing
            self.ser = serial.Serial(port=port,
                                     baudrate=baudrate,
                                     bytesize=serial.EIGHTBITS,
                                     parity=serial.PARITY_NONE,
                                     stopbits=serial.STOPBITS_ONE,
                                     xonxoff=True,
                                     timeout=0.1)
            self.get_logger().info(
                'Connection to the serial port is established! Press SERIAL button on the device'
            )
        except Exception as e:
            self.get_logger().error(
                f'Error occured dufing establishing the connection: {e}')
            self.ser = None

        self.timer = self.create_timer(0.1, self.timer_callback)

    def timer_callback(self):
        if self.ser is None or not self.ser.is_open:
            return

        try:
            # read data that came to the buffer as much as possible
            while self.ser.in_waiting > 0:
                raw_data = self.ser.read_until(
                    b'\r')  # Single data string ends with carriage return
                if raw_data:
                    text_data = raw_data.decode('ascii',
                                                errors='ignore').strip()
                    if text_data:
                        try:
                            # Convert received string to float
                            lux_value = float(text_data.split()[0])

                            # Covert the value to sensor_msgs.msg.Illuminance
                            msg = Illuminance()
                            msg.header.stamp = self.get_clock().now().to_msg()
                            msg.header.frame_id = self.frame_id
                            msg.illuminance = lux_value
                            msg.variance = 0.0  # 0 is interpreted as variance unknown

                            self.publisher_.publish(msg)

                        except ValueError:
                            # Since some information like header on the start of stream cannot convert to the value,
                            # Skip them
                            pass
        except Exception as e:
            self.get_logger().error(f'Data read error: {e}')

    def destroy_node(self):
        # Close the serial port safely on termination
        if self.ser and self.ser.is_open:
            self.ser.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = HD2102Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
