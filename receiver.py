#!/usr/bin/env python3
# CS 436 Assignment 2 - Receiver
# Receives data packets from the sender via the network emulator,
# sends selective ACKs, buffers data, and writes the output file in order.

import sys
import os
import socket

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nemulator'))
from packet import Packet


def main():
    if len(sys.argv) != 5:
        print("Usage: receiver <emulator_host> <emulator_ack_port> <receiver_data_port> <output_filename>")
        sys.exit(1)

    emulator_host = sys.argv[1]
    emulator_ack_port = int(sys.argv[2])
    receiver_data_port = int(sys.argv[3])
    output_filename = sys.argv[4]

    # Set up UDP sockets
    recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    recv_sock.bind(('', receiver_data_port))
    send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    received_data = {}  # seqnum -> data string
    arrival_log = open('arrival.log', 'w')

    while True:
        data, _ = recv_sock.recvfrom(1024)
        pkt = Packet(data)
        typ, seqnum, length, pkt_data = pkt.decode()

        if typ == 1:  # DATA packet
            # Log every arriving data packet (including duplicates)
            arrival_log.write("{}\n".format(seqnum))

            # Always ACK the packet
            ack_pkt = Packet(0, seqnum, 0, "")
            send_sock.sendto(ack_pkt.encode(), (emulator_host, emulator_ack_port))

            # Buffer only if not a duplicate
            if seqnum not in received_data:
                received_data[seqnum] = pkt_data

        elif typ == 2:  # EOT packet
            # Send EOT back to sender
            eot_pkt = Packet(2, seqnum, 0, "")
            send_sock.sendto(eot_pkt.encode(), (emulator_host, emulator_ack_port))

            # Write received data to file in sequence-number order
            with open(output_filename, 'w') as f:
                for seq in sorted(received_data.keys()):
                    f.write(received_data[seq])
            break

    arrival_log.close()
    recv_sock.close()
    send_sock.close()


if __name__ == '__main__':
    main()
