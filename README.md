# ack-and-forth

A reliable data transfer protocol over unreliable networks. Handles packet loss, reordering, and duplicates so your data always gets there.

## Programs and Parameters

### Network Emulator (provided)

```
./nemulator/nEmulator <fwd_port> <recv_addr> <recv_port> <bwd_port> <sender_addr> <sender_port> <max_delay_ms> <drop_prob> <verbose>
```

### Sender

```
./sender.py <emulator_host> <emulator_port> <sender_ack_port> <timeout_ms> <input_file>
```

| Parameter | Description |
|-----------|-------------|
| emulator_host | Host address of the network emulator |
| emulator_port | UDP port used by the emulator to receive data from the sender |
| sender_ack_port | UDP port used by the sender to receive ACKs from the emulator |
| timeout_ms | Timeout interval in milliseconds |
| input_file | Name of the file to transfer |

**Output files**: `seqnum.log`, `ack.log`

### Receiver

```
./receiver.py <emulator_host> <emulator_ack_port> <receiver_data_port> <output_file>
```

| Parameter | Description |
|-----------|-------------|
| emulator_host | Hostname of the network emulator |
| emulator_ack_port | UDP port used by the emulator to receive ACKs from the receiver |
| receiver_data_port | UDP port used by the receiver to receive data from the emulator |
| output_file | Name of the file to write received data into |

**Output files**: `arrival.log`

## Example (three separate terminals/machines)

```bash
# Terminal 1 (emulator): host1
./nemulator/nEmulator 9991 host2 9994 9993 host3 9992 1 0.2 1

# Terminal 2 (receiver): host2
./receiver host1 9993 9994 output.txt

# Terminal 3 (sender): host3
./sender host1 9991 9992 50 input.txt
```

Start in order: emulator, receiver, sender.
