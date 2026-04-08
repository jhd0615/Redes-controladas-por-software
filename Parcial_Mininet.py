
# Parcial Practico - Archivo de configuración de MININET
# Autor: Juan Sebastián Hernández

from mininet.net import Mininet
from mininet.node import Node, Host
from mininet.cli import CLI
from mininet.log import setLogLevel, info

def myNetwork():
    net = Mininet(topo=None, build=False)

    info( '*** Creando Nodos\n' )
    # Routers
    r1 = net.addHost('r1', cls=Node)
    r2 = net.addHost('r2', cls=Node) # Router Central (Core)
    r3 = net.addHost('r3', cls=Node)
    r4 = net.addHost('r4', cls=Node) # Router intermedio LAN Central

    # Hosts
    h1 = net.addHost('h1', cls=Host, ip='192.168.7.2/27', defaultRoute='via 192.168.7.1')
    h2 = net.addHost('h2', cls=Host, ip='192.168.7.34/28', defaultRoute='via 192.168.7.33')
    h3 = net.addHost('h3', cls=Host, ip='192.168.7.50/29', defaultRoute='via 192.168.7.49')

    info( '*** Creando Enlaces\n' )
    net.addLink(h1, r1) # LAN Izq
    net.addLink(h3, r3) # LAN Der
    net.addLink(h2, r4) # LAN Central (conectada a R4)

    # Conexiones entre Routers
    net.addLink(r1, r2) # R1 <-> R2
    net.addLink(r2, r4) # R2 <-> R4 
    net.addLink(r2, r3) # R2 <-> R3
    

    net.start()

    info( '*** Configurando IPs y Forwarding\n' )
    for r in [r1, r2, r3, r4]:
        r.cmd('sysctl -w net.ipv4.ip_forward=1')

    # Interfaces R1
    r1.cmd('ifconfig r1-eth0 192.168.7.1 netmask 255.255.255.224') # LAN
    r1.cmd('ifconfig r1-eth1 192.168.7.57 netmask 255.255.255.252') # Hacia R2

    # Interfaces R2 (Core)
    r2.cmd('ifconfig r2-eth0 192.168.7.58 netmask 255.255.255.252') # Hacia R1
    r2.cmd('ifconfig r2-eth1 192.168.7.61 netmask 255.255.255.252') # Hacia R4
    r2.cmd('ifconfig r2-eth2 192.168.7.65 netmask 255.255.255.252') # Hacia R3
    

    # Interfaces R3
    r3.cmd('ifconfig r3-eth0 192.168.7.49 netmask 255.255.255.248') # LAN
    r3.cmd('ifconfig r3-eth1 192.168.7.66 netmask 255.255.255.252') # Hacia R2

    # Interfaces R4 (Intermedio)
    r4.cmd('ifconfig r4-eth0 192.168.7.33 netmask 255.255.255.240') # LAN
    r4.cmd('ifconfig r4-eth1 192.168.7.62 netmask 255.255.255.252') # Hacia R2

    info( '*** Configurando Rutas Estáticas\n' )
    # R1 necesita llegar a LAN Central y Derecha
    r1.cmd('ip route add 192.168.7.32/28 via 192.168.7.58')
    r1.cmd('ip route add 192.168.7.48/29 via 192.168.7.58')

    # R2 (Core) conoce todo
    r2.cmd('ip route add 192.168.7.0/27 via 192.168.7.57')
    r2.cmd('ip route add 192.168.7.48/29 via 192.168.7.66')
    r2.cmd('ip route add 192.168.7.32/28 via 192.168.7.62')

    # R3 necesita llegar a LAN Izq y Central
    r3.cmd('ip route add 192.168.7.0/27 via 192.168.7.65')
    r3.cmd('ip route add 192.168.7.32/28 via 192.168.7.65')

    # R4 necesita llegar a LAN Izq y Derecha
    r4.cmd('ip route add 192.168.7.0/27 via 192.168.7.61')
    r4.cmd('ip route add 192.168.7.48/29 via 192.168.7.61')

    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    myNetwork()