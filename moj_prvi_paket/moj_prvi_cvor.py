import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from rclpy.clock import Clock
from rclpy.duration import Duration
from math import sin
from moje_poruke.msg import MojaPrvaPoruka
from threading import Thread
from moje_poruke.srv import MojServis

def main() -> None:
    rclpy.init()
    node = Node('prvi_cvor')
    node.declare_parameter('prag_temperature', rclpy.Parameter.Type.DOUBLE)
    node.declare_parameter('ime_teme',"moja_prva_tema")
    node.declare_parameter('frekvencija', 12.0)
    thread = Thread(target = rclpy.spin, args=(node,), daemon=True)
    thread.start()

    ime_teme = node.get_parameter('ime_teme')
    publisher = node.create_publisher(MojaPrvaPoruka, 
        ime_teme.get_parameter_value().string_value, 10)

    clock = node.get_clock()
    clock_2 = node.get_clock()

    i = 0
    msg = MojaPrvaPoruka()

    srednja_vrednost = node.create_client(MojServis, 'srednja_vrednost_niza')

    frekvencija = node.get_parameter('frekvencija').get_parameter_value().double_value

    rate = node.create_rate(frekvencija)

    niz_temperatura = []

    niz_rezultata = []
    logger = node.get_logger()
    while rclpy.ok():
        i += 1
        msg.temperatura = 25.0 + 10*sin(i/100.0)
        niz_temperatura.append(msg.temperatura)
        prag_temperature = node.get_parameter('prag_temperature')
        prag = prag_temperature.get_parameter_value().double_value
        logger.info(f"Saljem poruku {i} sa temperaturom {msg.temperatura} i pragom {prag}")
        msg.poruka = "Vruće je" if msg.temperatura > prag else "Hladno je"
        msg.niz_brojeva = [ (i + x) % 128 for x in range(10)]
        msg.boja.r = 1.0
        msg.boja.g = 0.0
        msg.boja.b = 0.0
        msg.boja.a = 1.0
        publisher.publish(msg)
        

        if len(niz_temperatura)> 10:
            niz_temperatura.pop(0)

            request = MojServis.Request()
            request.niz = niz_temperatura
            niz_rezultata.append(srednja_vrednost.call_async(request))
            logger.debug(f"Pozvao sam servis")

        for result in niz_rezultata:
            if result.done():
                logger.warning(f"Srednja vrednost: {result.result().srednja_vrednost}, Standardna devijacija: {result.result().standardna_devijacija}")
                niz_rezultata.remove(result)

        clock_2.sleep_for(Duration(seconds=0.1))
        rate.sleep()
        

        

if __name__ == '__main__':
    main()
