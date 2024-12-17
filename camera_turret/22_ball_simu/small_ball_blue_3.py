import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import SetEntityState

class MoveObject(Node):
    def __init__(self):
        super().__init__('move_object_node')
        self.client = self.create_client(SetEntityState, '/set_entity_state')
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Servis bekleniyor...')

    def move_to_position(self, model_name, x, y, z):
        # Servis isteği oluştur
        request = SetEntityState.Request()
        request.state.name = model_name
        request.state.pose.position.x = float(x)
        request.state.pose.position.y = float(y)
        request.state.pose.position.z = float(z)
        request.state.pose.orientation.w = 1.0  # Dönüş olmadan sabit duruyor
        request.state.reference_frame = 'world'

        # Servisi çağır
        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        if future.result() is not None:
            self.get_logger().info(f"{model_name} belirtilen konuma taşındı: x={x}, y={y}, z={z}")
        else:
            self.get_logger().error(f"{model_name} taşınırken hata oluştu.")


def main(args=None):
    rclpy.init(args=args)
    move_object_node = MoveObject()

    # Model ismi Gazebo simülasyonundaki nesne adına göre değiştirilmelidir
    model_name = 'small_ball_blue_3'

    x = 7.5
    y = -7.5
    z = 2
    pay = 0.01

    try:
        while rclpy.ok():
            # (-7.5,4) - (-7.5,1) aralığı
            while z <= 4:
                z = z - pay
                y = -7.5
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if z <= 1:
                    break

            # (-7.5,1) - (-6.5,1) aralığı
            while y >= -7.5:
                y = y + pay
                z = 1
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if y >= -6.5:
                    break

            # (-6.5,1) - (-6.5,2) aralığı
            while z >= 1:
                z = z + pay
                y = -6.5
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if z >= 2:
                    break
                
            # (-6.5,2) - (7.5,2) aralığı
            while y >= -6.5:
                y = y + pay
                z = 2
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if y >= 7.5:
                    break
                
            # (7.5,2) - (7.5,10) aralığı
            while z >= 2:
                z = z + pay
                y = 7.5
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if z >= 10:
                    break
                
            # (7.5,10) - (-7.5,10) aralığı
            while y <= 7.5:
                y = y - pay
                z = 10
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if y <= -7.5:
                    break

            # (-7.5,10) - (-7.5,7) aralığı
            while z <= 10:
                z = z - pay
                y = -7.5
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if z <= 7:
                    break
                
            # (-7.5,7) - (4.5,7) aralığı
            while y >= -7.5:
                y = y + pay
                z = 7
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if y >= 4.5:
                    break

            # (4.5,7) - (4.5,4) aralığı
            while z <= 7:
                z = z - pay
                y = 4.5
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if z <= 4:
                    break
                
            # (4.5,4) - (-7.5,4) aralığı
            while y <= 4.5:
                y = y - pay
                z = 4
                x = 7.5
                move_object_node.move_to_position(model_name, x, y, z)
                if y <= -7.5:
                    break

            

            
                
            
                
            
    except KeyboardInterrupt:
        move_object_node.get_logger().info("Hareket işlemi durduruldu.")
    finally:
        move_object_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
