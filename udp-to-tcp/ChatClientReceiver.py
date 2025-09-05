import socket
import sys
import time
import argparse
import hashlib
import pickle

def makePKT(fileNameToSend, sequenceNum, data):
    pkt = ({'fileName': fileNameToSend, 'seqNum': sequenceNum, 'data': data})
    pkt = pickle.dumps(pkt)
    checkSum = (createCheckSum(pkt))
    pkt = pickle.loads(pkt)
    pkt["checkSum"] = checkSum
    print(pkt)
    pkt = pickle.dumps(pkt)
    return pkt

def createCheckSum(pkt):
    checksum = hashlib.md5(pkt)
    checksum = checksum.hexdigest()
    return checksum

def checkCheckSum(pkt):
    pkt = pickle.loads(pkt)
    checksum = pkt.get("checkSum")
    try:
        del pkt["checkSum"]
    except:
        return False
    pkt = pickle.dumps(pkt)
    newCheckSum = createCheckSum(pkt)
    
    return checksum == newCheckSum

def createACK(expectedSeqNum):
    pkt = ({"seqNum": expectedSeqNum})
    pkt = pickle.dumps(pkt)
    checkSum = createCheckSum(pkt)
    pkt = pickle.loads(pkt)
    pkt["checkSum"] = checkSum
    pkt = pickle.dumps(pkt)
    return pkt

def reliableReceiver(server, port):
    
    serverIP = socket.gethostbyname(server)
    serverPort = port

    receiverSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    receiverSocket.settimeout(0.1)
    response1 = False
    response2 = False
    expectedseqnum = 1

    while response1 == False:
        receiverSocket.sendto("NAME howieRec".encode(), (serverIP, serverPort))
        confirmation = receiverSocket.recvfrom(2048)
        print(confirmation)
        if(confirmation):
            response1 = True
    
    while response2 == False:
        receiverSocket.sendto("CONN howieSend".encode(), (serverIP, serverPort))
        confirmation = receiverSocket.recvfrom(2048)
        print(confirmation)
        if(confirmation):
            response2 = True
    
    eof = False
    opened = False
    lastPacketGot = time.time()

    while True:
        if eof:
            break

        try:
            pkt, clientAddress = receiverSocket.recvfrom(2048)
            isNotCorrupt = checkCheckSum(pkt)
            if isNotCorrupt:
                
                
                pkt = pickle.loads(pkt)
                if pkt["seqNum"] == expectedseqnum:
                    if(pkt["fileName"] != "output"):
                        if opened == False:
                            file = open(pkt["fileName"], "wb")
                            opened = True
                    
                        if pkt["data"]:
                            file.write(pkt["data"])
                            file.seek(0,2)
                        else:
                            eof = True
                        expectedseqnum = expectedseqnum + 1
                        
                        ack = createACK(expectedseqnum)
                        receiverSocket.sendto(ack, (serverIP, serverPort))
                        print("sent ACK", expectedseqnum)

                    else:
                        if pkt:
                                print(pkt["data"])
                        else:
                            eof = True
                        expectedseqnum = expectedseqnum + 1
                        
                        ack = createACK(expectedseqnum)
                        receiverSocket.sendto(ack, (serverIP, serverPort))
                        print("sent ACK", expectedseqnum)

                else:
                    
                    

                    ack = createACK(expectedseqnum)
                    receiverSocket.sendto(ack, (serverIP, serverPort))

            else:
                print("Corrupt packet")

        except:
            if eof:
                if time.time() - lastPacketGot > 10:
                    break

    try:
        file.close()
    except:
        pass
    receiverSocket.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--server", type=str, default="date.cs.umass.edu")
    parser.add_argument("-p", "--port", type=int, default=8888)
    args = parser.parse_args()
    reliableReceiver(args.server, args.port)