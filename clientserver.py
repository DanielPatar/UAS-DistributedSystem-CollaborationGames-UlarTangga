import socket
import sys
import os

SERVER_IP = '127.0.0.1'  
PORT = 5555

def clear_screen(): 
    os.system('cls' if os.name == 'nt' else 'clear')

def start_client():
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        client.connect((SERVER_IP, PORT))
    except Exception as e:
        print(f"Gagal konek: {e}")
        sys.exit()

    print(f"Terhubung ke Server {SERVER_IP}.")
    
    try:
        username = input("Masukkan Username Anda untuk bermain: ")
        client.send(username.encode('utf-8'))
        print("Menunggu pemain lain bergabung...")
    except:
        return

    while True:
        try:
            pesan = client.recv(8192).decode('utf-8')
            
            if not pesan:
                break

            broadcastSemua = pesan
            
            if "[CLS]" in pesan:
                clear_screen()
                broadcastSemua = broadcastSemua.replace("[CLS]", "")
            
            giliranku = False
            if "YOUR_TURN" in broadcastSemua:
                giliranku = True
                broadcastSemua = broadcastSemua.replace("YOUR_TURN", "")
            
            if broadcastSemua.strip():
                print(broadcastSemua)
            
            if giliranku:
                try:
                    print("\n" + "!"*30)
                    input(" [GILIRANMU] Tekan ENTER untuk lempar dadu...")
                    client.send("ROLL".encode('utf-8'))
                except EOFError:
                    break

        except Exception as e:
            print(f"Terjadi error jaringan: {e}")
            break

    client.close()

if __name__ == "__main__":
    start_client()