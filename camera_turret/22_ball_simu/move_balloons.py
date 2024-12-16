import rclpy
from rclpy.node import Node
from gazebo_msgs.msg import ModelState
from geometry_msgs.msg import Pose

class MoveModel(Node):
    def __init__(self):
        super().__init__('move_model_node')
        self.publisher = self.create_publisher(ModelState, '/gazebo/set_model_state', 10)

    def move_model(self, model_name, x, y, z):
        # ModelState mesajını oluştur
        model_state = ModelState()
        model_state.model_name = model_name
        model_state.pose = Pose()
        model_state.pose.position.x = x
        model_state.pose.position.y = y
        model_state.pose.position.z = z
        model_state.pose.orientation.w = 1.0  # Yönelim değerini sabit tutuyoruz (yatay)
        model_state.reference_frame = "world"  # Koordinat sistemini 'world' olarak ayarlıyoruz

        # Modelin konumunu Gazebo'ya gönder
        self.publisher.publish(model_state)
        self.get_logger().info(f"Model '{model_name}' yeni konumuna taşındı: ({x}, {y}, {z})")

def main(args=None):
    rclpy.init(args=args)
    move_model_node = MoveModel()

    # Model adı ve yeni konumu belirleyin
    model_name = "big_ball_blue"  # Gazebo'daki model adı
    x, y, z = 5.0, 5.0, 2.0  # Yeni konum

    try:
        move_model_node.move_model(model_name, x, y, z)
        rclpy.spin_once(move_model_node)  # Hemen çıkmasın diye bekle
    except KeyboardInterrupt:
        move_model_node.get_logger().info("Hareket işlemi durduruldu.")
    finally:
        move_model_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
