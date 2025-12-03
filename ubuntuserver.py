import socket
import random
import time

HOST = '127.0.0.1'
PORT = 5555

def get_board_string(posisi, nama):
    output = "" 
    output += "\n" + "="*55 + "\n"
    output += "  PAPAN ULAR TANGGA  ".center(55) + "\n"
    output += "="*55 + "\n"

    for row in range(9, -1, -1):
        border = "+-----" * 10 + "+"
        
        if row % 2 == 0:
            range_nums = range(row * 10 + 1, row * 10 + 11)
        else:
            range_nums = range(row * 10 + 10, row * 10, -1)

        garisBorderMatriks = "|"
        for num in range_nums:
            jumlahPlayer = []
            for i, pos in enumerate(posisi):
                if pos == num:
                    p_code = nama[i][:3].upper() 
                    jumlahPlayer.append(p_code)
            
            if jumlahPlayer:
                marker = "&".join(jumlahPlayer)
                if len(marker) > 5: marker = marker[:5]
                garisBorderMatriks += f" {marker:^3} |"
            else:
                garisBorderMatriks += f" {num:^3} |"
        
        output += border + "\n"
        output += garisBorderMatriks + "\n"
    
    output += border + "\n"
    
    output += "POSISI PEMAIN:\n"
    for i, name in enumerate(nama):
        output += f"[{name[:3].upper()}] {name}: Kotak {posisi[i]}\n"
    output += "-" * 55 + "\n"
    return output

def posisiUlarTangga(pos):
    tangga = {3: 24, 14: 42, 30: 60, 55: 80, 72: 91}
    ular = {97: 78, 95: 18, 88: 24, 65: 40, 52: 11}
    notif = ""
    if pos in tangga:
        notif = f"  [!] KAMU BERHASIL NAIK TANGGA ke {tangga[pos]}!"
        return tangga[pos], notif
    if pos in ular:
        notif = f"  [!] KAMU KEGIGIT ULAR dan jatuh ke {ular[pos]}!"
        return ular[pos], notif
    return pos, ""

def broadcast(clients, pesan):
    for client in clients:
        try:
            client.send(pesan.encode('utf-8'))
        except:
            pass

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    
    try:
        server.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPIDLE, 60)
        server.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPINTVL, 10)
        server.setsockopt(socket.IPPROTO_TCP, socket.TCP_KEEPCNT, 5)
    except:
        pass

    server.bind((HOST, PORT))
    server.listen(3)
    
    print(f"[SERVER] Berjalan di {HOST}:{PORT}. Menunggu 3 pemain...")

    clients = []
    nama = []        
    posisi = []    

    while len(clients) < 3:
        client_socket, addr = server.accept()
        client_socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
        
        try:
            name_data = client_socket.recv(1024).decode('utf-8')
            if not name_data: name_data = f"Player {len(clients)+1}" 
        except:
            name_data = f"Player {len(clients)+1}"
            
        print(f"Masuk: {name_data} dari {addr}")
        
        clients.append(client_socket)
        nama.append(name_data)
        posisi.append(1) 
        
        notif = f"Halo {name_data}! Menunggu pemain lain ({len(clients)}/3)..."
        client_socket.send(notif.encode('utf-8'))

    print("\nSemua pemain telah terhubung. Memulai game...")
    time.sleep(1)

    giliran = 0
    game_over = False

    while not game_over:
        current_socket = clients[giliran]
        p_name = nama[giliran]
        p_pos = posisi[giliran]

        board_str = get_board_string(posisi, nama)
        
        info_notif = f"\n>>> Giliran {p_name} (Posisi: {p_pos})"
        full_packet = "[CLS]" + board_str + info_notif
        broadcast(clients, full_packet)
        
        time.sleep(0.2) 
        
        try:
            current_socket.send("YOUR_TURN".encode('utf-8'))
            current_socket.settimeout(300.0)
            data = current_socket.recv(1024).decode('utf-8')
            current_socket.settimeout(None)
        except:
            print(f"Koneksi {p_name} putus.")
            break

        roll = random.randint(2, 12)
        moveNotif = f"\n  > {p_name} melempar dadu: {roll}"
        
        posSekarang = p_pos + roll
        kelebihan = ""
        
        if posSekarang == 100:
            posAkhir = 100
        elif posSekarang > 100:
            excess = posSekarang - 100
            posAkhir = 100 - excess
            kelebihan = f"\n  > Lewat 100! Mundur ke {posAkhir}"
        else:
            posAkhir = posSekarang
            
        posAkhir, special_notif = posisiUlarTangga(posAkhir)
        posisi[giliran] = posAkhir
        
        result_text = moveNotif + kelebihan + special_notif + f"\n  > Posisi {p_name} sekarang: {posAkhir}\n"
        broadcast(clients, result_text)
        
        if posAkhir == 100:
            win_notif = f"\n{'='*40}\n SELAMAT! {p_name} MENANG!\n{'='*40}"
            broadcast(clients, win_notif)
            game_over = True
        
        time.sleep(2)
        giliran = (giliran + 1) % 3

    for c in clients: c.close()
    server.close()

if __name__ == "__main__":
    start_server()