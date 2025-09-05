import json
import pickle
from re import A
import socket
import sys
import time
import argparse
import hashlib

def makePKT(fileNameToSend, sequenceNum, data):
    pkt = ({'fileName': fileNameToSend, 'seqNum': sequenceNum, 'data': data})
    pkt = pickle.dumps(pkt)
    checkSum = (createCheckSum(pkt))
    pkt = pickle.loads(pkt)
    pkt["checkSum"] = checkSum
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

def reliableSender(server, port, file1, file2):

    print(server, port, file1, file2)

    serverIP = socket.gethostbyname(server)
    serverPort = port
    filename = file1
    fileNameToSend = file2

    senderSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    senderSocket.settimeout(0.1)

    base = 1
    seqNum = 1
    windowSize = 16
    window = []
    done = False
    lastACKGot = time.time()
    connected1 = False
    connected2 = False
    quitted = False

    if(connected2 == False):
        senderSocket.sendto("NAME howieSend".encode(), (serverIP, serverPort))
        confirmation = senderSocket.recvfrom(2048)
        print(confirmation)
        if(confirmation):
            connected2 = True

    if(connected1 == False):
        senderSocket.sendto("CONN howieRec".encode(), (serverIP, serverPort))
        confirmation = senderSocket.recvfrom(2048)
        print(confirmation)
        if(confirmation):
            connected1 = True
    
    

    if(file1 == "input"):
        data = input()
        while not done or window:
            
            if (seqNum < base + windowSize) and not done:
                if(data == 'QUIT'):
                    if(quitted == False):
                        senderSocket.sendto("QUIT".encode(), (serverIP, serverPort))
                        confirmation = senderSocket.recvfrom(2048)
                        print(confirmation)
                        if(confirmation):
                            quitted = True
                            done = True
                            break
                else:    
                    
                    sendPKT = makePKT(fileNameToSend, seqNum, data)
                    
                    senderSocket.sendto(sendPKT, (serverIP, serverPort))
                    
                    seqNum = seqNum + 1
                    
                    
                    window.append(sendPKT)
                    
                    data = input()
        
            try:
                pkt, serverAddress = senderSocket.recvfrom(2048)
                isNotCorrupt = checkCheckSum(pkt)
                pkt = pickle.loads(pkt)
                print(pkt)
                if isNotCorrupt:
                    print("got ACK", pkt["seqNum"])
                    
                    
                    while pkt["seqNum"] > base and window:
                        lastACKGot = time.time()
                        del window[0]
                        base = base + 1
                else:
                    
                    print("Corrupt Packet")
            
            except:
                if time.time() - lastACKGot > 0.1:
                    
                    print("resending")
                    for pkt in window:
                        senderSocket.sendto(pkt, (serverIP, serverPort))
                    

    else:
        file = open(filename, 'rb')
        data = file.read(1024)
        while not done or window:
            
            if (seqNum < base + windowSize) and not done:
                
                
                sendPKT = makePKT(fileNameToSend, seqNum, data)
                
                senderSocket.sendto(sendPKT, (serverIP, serverPort))
                print("sent")
                
                seqNum = seqNum + 1
                
                if(not data):
                    done = True
                
                window.append(sendPKT)
                
                data = file.read(1024)
        
            try:
                pkt, serverAddress = senderSocket.recvfrom(2048)
                isNotCorrupt = checkCheckSum(pkt)
                pkt = pickle.loads(pkt)
                if isNotCorrupt:
                    print("got ACK", pkt["seqNum"])
                    
                    
                    while pkt["seqNum"] > base and window:
                        lastACKGot = time.time()
                        del window[0]
                        base = base + 1
                else:
                    
                    print("Corrupt Packet")
            
            except:
                if time.time() - lastACKGot > 0.1:
                    
                    print("resending")
                    for pkt in window:
                        senderSocket.sendto(pkt, (serverIP, serverPort))
                   

    try:
        file.close()
    except:
        pass
    senderSocket.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-s", "--server", type=str, default="date.cs.umass.edu")
    parser.add_argument("-p", "--port", type=int, default=8888)
    parser.add_argument("-t", "--fileNames", type=str, nargs=2, default = ["input", "output"])
    args = parser.parse_args()
    reliableSender(args.server, args.port, args.fileNames[0], args.fileNames[1])