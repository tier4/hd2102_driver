import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Illuminance
import serial
from typing import Callable, Optional
import threading


class HD2102Receiver():

    def __init__(
        self,
        port: str,
        baudrate: int,
        post_process: Optional[Callable[[float], None]] = None,
        info_logger=None,
        error_logger=None,
    ):

        self.info_logger = info_logger
        self.error_logger = error_logger
        self.post_process = post_process

        self.log_info(f'Connecting to [{port}]...')
        try:
            self.ser = serial.Serial(port=port,
                                     baudrate=baudrate,
                                     bytesize=serial.EIGHTBITS,
                                     parity=serial.PARITY_NONE,
                                     stopbits=serial.STOPBITS_ONE,
                                     xonxoff=True,
                                     timeout=0.1)
            self.log_info(
                'Connection to the serial port is established! Press SERIAL button on the device'
            )
        except Exception as e:
            self.log_error(
                f'Error occured dufing establishing the connection: {e}')
            self.ser = None

    def log_info(self, msg):
        if self.info_logger is not None:
            self.info_logger(msg)

    def log_error(self, msg):
        if self.error_logger is not None:
            self.error_logger(msg)

    def receive(self, terminate_event):
        if self.ser is None or not self.ser.is_open:
            return

        while not terminate_event.wait(timeout=0.1):
            try:
                # read data that came to the buffer as much as possible
                if self.ser.in_waiting > 0:
                    raw_data = self.ser.read_until(
                        b'\r')  # Single data string ends with carriage return
                    if raw_data:
                        text_data = raw_data.decode('ascii',
                                                    errors='ignore').strip()
                        if text_data:
                            try:
                                # Convert received string to float
                                lux_value = float(text_data.split()[0])
                                if self.post_process is not None:
                                    self.post_process(lux_value)
                            except ValueError:
                                # Since some information like header on the start of stream cannot convert to the value,
                                # Skip them
                                pass
            except Exception as e:
                self.log_error(f'Data read error: {e}')

        # Close the serial port safely on termination
        if self.ser and self.ser.is_open:
            self.ser.close()
            self.log_info('serial communication is terminated successfully')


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

        # Construct receiver instance
        self.receiver = HD2102Receiver(
            str(port),
            int(baudrate),
            self.publish,
            self.get_logger().info,
            self.get_logger().error,
        )

        # Start receiving in the other thread
        self.terminate_event = threading.Event()
        self.receive_thread = threading.Thread(target=self.receiver.receive,
                                               args=(self.terminate_event, ),
                                               daemon=True)
        self.receive_thread.start()

    def publish(self, lux_value):
        # Covert the value to sensor_msgs.msg.Illuminance
        msg = Illuminance()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = self.frame_id
        msg.illuminance = lux_value
        msg.variance = 0.0  # 0 is interpreted as variance unknown
        self.publisher_.publish(msg)

    def destroy_node(self):
        # Notify the receiver thread to terminate the process
        self.terminate_event.set()
        self.receive_thread.join()


def main(args=None):
    rclpy.init(args=args)
    node = HD2102Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        rclpy.try_shutdown()
        node.destroy_node()


if __name__ == '__main__':
    main()
