#!/usr/bin/env python3
# CS 436 Assignment 2 - Sender
# Reliably transfers a text file to the receiver via the network emulator
# using selective ACKs with timeout-based retransmission.

import sys
import os
import socket
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nemulator'))
from packet import Packet

MAX_DATA_LEN = 500


def main():
    if len(sys.argv) != 6:
        print("Usage: sender <emulator_host> <emulator_port> <sender_ack_port> <timeout_ms> <filename>")
        sys.exit(1)

    emulator_host = sys.argv[1]
    emulator_port = int(sys.argv[2])
    sender_ack_port = int(sys.argv[3])
    timeout_ms = int(sys.argv[4])
    filename = sys.argv[5]
    timeout_sec = timeout_ms / 1000.0

    # Read file and split into chunks of up to 500 characters
    with open(filename, 'r') as f:
        file_data = f.read()

    chunks = [file_data[i:i + MAX_DATA_LEN] for i in range(0, len(file_data), MAX_DATA_LEN)]
    num_packets = len(chunks)

    # Build data packets (type=1) with sequential seqnums starting at 0
    packets = [Packet(1, i, len(chunks[i]), chunks[i]) for i in range(num_packets)]
    eot_seqnum = num_packets  # EOT gets the next sequence number

    # Set up UDP sockets
    send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    recv_sock.bind(('', sender_ack_port))

    seqnum_log = open('seqnum.log', 'w')
    ack_log = open('ack.log', 'w')

    acked = set()  # set of seqnums that have been ACKed

    # --- Phase 1: Send all data packets ---
    for pkt in packets:
        send_sock.sendto(pkt.encode(), (emulator_host, emulator_port))
        seqnum_log.write("{}\n".format(pkt.seqnum))

    # --- Phase 2: Wait for ACKs, retransmit on timeout ---
    timer_start = time.time()

    while len(acked) < num_packets:
        remaining = timeout_sec - (time.time() - timer_start)

        if remaining <= 0:
            # Timeout: retransmit all non-ACKed packets and restart timer
            for pkt in packets:
                if pkt.seqnum not in acked:
                    send_sock.sendto(pkt.encode(), (emulator_host, emulator_port))
                    seqnum_log.write("{}\n".format(pkt.seqnum))
            timer_start = time.time()
            continue

        recv_sock.settimeout(remaining)
        try:
            data, _ = recv_sock.recvfrom(1024)
            ack_pkt = Packet(data)
            typ, seqnum, _, _ = ack_pkt.decode()
            if typ == 0:  # ACK packet
                ack_log.write("{}\n".format(seqnum))
                acked.add(seqnum)
        except socket.timeout:
            # Timeout: retransmit all non-ACKed packets and restart timer
            for pkt in packets:
                if pkt.seqnum not in acked:
                    send_sock.sendto(pkt.encode(), (emulator_host, emulator_port))
                    seqnum_log.write("{}\n".format(pkt.seqnum))
            timer_start = time.time()

    # --- Phase 3: EOT handshake ---
    eot_pkt = Packet(2, eot_seqnum, 0, "")
    send_sock.sendto(eot_pkt.encode(), (emulator_host, emulator_port))
    seqnum_log.write("{}\n".format(eot_seqnum))

    # Wait for EOT response from receiver (EOT assumed never lost)
    recv_sock.settimeout(None)
    while True:
        data, _ = recv_sock.recvfrom(1024)
        pkt = Packet(data)
        typ, seqnum, _, _ = pkt.decode()
        if typ == 2:  # EOT response
            ack_log.write("{}\n".format(seqnum))
            break
        elif typ == 0:  # Late ACK, still log it
            ack_log.write("{}\n".format(seqnum))

    seqnum_log.close()
    ack_log.close()
    send_sock.close()
    recv_sock.close()


if __name__ == '__main__':
    main()
