#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joy.hpp"
#include "std_msgs/msg/string.hpp"

class JoyToCommandNode : public rclcpp::Node
{
public:
    JoyToCommandNode() : Node("joy_to_command")
    {
        // Publisher: Komutları yayımlamak için
        publisher_ = this->create_publisher<std_msgs::msg::String>("command_topic", 10);

        // Subscriber: Joystick verilerini almak için
        subscription_ = this->create_subscription<sensor_msgs::msg::Joy>(
            "joy_topic", 10, std::bind(&JoyToCommandNode::joy_callback, this, std::placeholders::_1));
    }

private:
    // Joystick verisini işleyen callback fonksiyonu
    void joy_callback(const sensor_msgs::msg::Joy::SharedPtr msg)
    {
        // Joystick butonlarına göre işlem yapılıyor
        std_msgs::msg::String command_msg;
        
        // Örneğin, ilk butonun durumu kontrol ediliyor (butonlar 0 veya 1 olabilir)
        if (msg->buttons[0] == 1) { // İlk buton basıldıysa
            command_msg.data = "Button 1 pressed!";
        } else {
            command_msg.data = "No button pressed.";
        }
        
        publisher_->publish(command_msg); // Komut yayımlanıyor
    }

    rclcpp::Publisher<std_msgs::msg::String>::SharedPtr publisher_;
    rclcpp::Subscription<sensor_msgs::msg::Joy>::SharedPtr subscription_;
};

int main(int argc, char **argv)
{
    // system("ros2 launch gazebo_ros gazebo.launch.py");
    // system("source /opt/ros/humble/setup.bash && source /home/erim/ros2_ws/install/setup.bash && ros2 launch gazebo_ros gazebo.launch.py world_name:=/home/erim/ros2_ws/src/worlds/new_simu.world");
    // ROS 2'yi başlatıyoruz
    rclcpp::init(argc, argv);

    // JoyToCommandNode nesnesi oluşturuluyor ve spin fonksiyonu başlatılıyor
    rclcpp::spin(std::make_shared<JoyToCommandNode>());

    // ROS 2'yi kapatıyoruz
    rclcpp::shutdown();
    return 0;
}
