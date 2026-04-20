from pox.core import core
import pox.openflow.libopenflow_01 as of

log = core.getLogger()

# {dpid: {mac: port}}
mac_table = {}

def _handle_ConnectionUp(event):
    dpid = event.dpid
    log.info("Switch %s connected", dpid)
    mac_table[dpid] = {}

def _handle_PacketIn(event):
    packet = event.parsed
    dpid = event.dpid
    in_port = event.port

    if not packet.parsed:
        return

    src = packet.src
    dst = packet.dst

    # Learn source MAC
    mac_table[dpid][src] = in_port
    log.info("Learned %s → port %s", src, in_port)

    if dst in mac_table[dpid]:
        out_port = mac_table[dpid][dst]
        log.info("Forwarding to port %s", out_port)

        msg = of.ofp_flow_mod()
        msg.match.dl_dst = dst
        msg.actions.append(of.ofp_action_output(port=out_port))
        event.connection.send(msg)

    else:
        log.info("Flooding")

        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        msg.in_port = in_port
        event.connection.send(msg)

def launch():
    core.openflow.addListenerByName("ConnectionUp", _handle_ConnectionUp)
    core.openflow.addListenerByName("PacketIn", _handle_PacketIn)
