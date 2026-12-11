# BY: Mahmoud Hamza Abdella  & Abdelraouf Hawash
# IN: 29 Apr 2023

import cv2
import socket
import time
import threading
import sys
import os
from pathlib import Path

repo_root = Path(__file__).resolve().parents[2]
pipeline_dir = repo_root / "02-hieroglyph-recognition-and-translation" / "pipeline"
sys.path.insert(0, str(pipeline_dir))
from stage2_detect_and_match import run_2

def translate(picture_path):  
    # processing...
    
    result =run_2(source=picture_path) 

    return result

def receiveThread(conn):
    conn.settimeout(3)
    tmp = b''
    line = True
    while line:
        try:
            line = conn.recv(1024*4)
        except socket.timeout:
            # print("socket time out!")
            break
        tmp += line

    # save received image
    # print("receive end, file len:", len(tmp))
    path = Path(__file__).resolve().parent / "tmp" / "picture.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    file = open(path, 'wb')
    file.write(tmp)
    file.close()
    # get translation result
    translation_result = translate(str(path))
    if translation_result:
        conn.send(bytes(translation_result, 'utf-8'))
    else:
        conn.send(b'')
    # close connection
    conn.close()
    print('connection closed')

def server():
    local_ip = ""
    local_port = 5002
    ip_port = (local_ip, local_port)
    sk = socket.socket()
    sk.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sk.bind(ip_port)
    sk.listen(50)
    print("accept now,wait for clients")
    while True:
        conn, addr = sk.accept()
        print("connected to client with ip:", addr[0])
        t = threading.Thread(target=receiveThread, args=(conn,))
        t.Daemon = True
        t.start()

server()
