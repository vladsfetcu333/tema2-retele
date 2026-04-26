import socket

HOST        = '127.0.0.1'
PORT        = 9999
BUFFER_SIZE = 1024

clients  = {}
messages = {}
next_id  = 1


def handle_connect(addr):
    if addr in clients:
        return "EROARE: Esti deja conectat la server."
    clients[addr] = True
    print(f"[SERVER] Client nou conectat: {addr}")
    return f"OK: Conectat cu succes. Clienti activi: {len(clients)}"


def handle_disconnect(addr):
    if addr not in clients:
        return "EROARE: Nu esti conectat la server."
    del clients[addr]
    print(f"[SERVER] Client deconectat: {addr}")
    return "OK: Deconectat cu succes. La revedere!"


def handle_publish(addr, arg):
    global next_id
    if addr not in clients:
        return "EROARE: Nu esti conectat la server."
    if not arg.strip():
        return "EROARE: Mesajul nu poate fi gol."
    msg_id = next_id
    messages[msg_id] = {"autor": addr, "text": arg}
    next_id += 1
    print(f"[SERVER] Mesaj salvat: ID={msg_id}, autor={addr}")
    return f"OK: Mesaj publicat cu ID={msg_id}"


def handle_delete(addr, arg):
    if addr not in clients:
        return "EROARE: Nu esti conectat la server."
    if not arg.strip().isdigit():
        return "EROARE: ID-ul mesajului trebuie sa fie un numar intreg."
    msg_id = int(arg.strip())
    if msg_id not in messages:
        return "EROARE: Nu exista mesaj cu acest ID."
    if messages[msg_id]["autor"] != addr:
        return "EROARE: Nu poti sterge mesajul altcuiva."
    del messages[msg_id]
    return f"OK: Mesajul cu ID={msg_id} a fost sters."


def handle_list(addr):
    if addr not in clients:
        return "EROARE: Nu esti conectat la server."
    if not messages:
        return "OK: Nu exista mesaje publicate."
    lines = [f"ID = {mid} | {msg['text']}" for mid, msg in messages.items()]
    return "OK: Lista mesajelor:\n" + "\n".join(lines)


def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((HOST, PORT))

    print("=" * 50)
    print(f"  SERVER UDP pornit pe {HOST}:{PORT}")
    print("  Asteptam mesaje de la clienti...")
    print("=" * 50)

    handlers = {
        'CONNECT':    lambda addr, arg: handle_connect(addr),
        'DISCONNECT': lambda addr, arg: handle_disconnect(addr),
        'PUBLISH':    handle_publish,
        'DELETE':     handle_delete,
        'LIST':       lambda addr, arg: handle_list(addr),
    }

    while True:
        try:
            raw, addr = server_socket.recvfrom(BUFFER_SIZE)
            message = raw.decode('utf-8').strip()
            parts   = message.split(' ', 1)
            command = parts[0].upper()
            arg     = parts[1] if len(parts) > 1 else ''

            print(f"\n[PRIMIT] De la {addr}: '{message}'")

            handler  = handlers.get(command)
            response = handler(addr, arg) if handler else (
                f"EROARE: Comanda '{command}' este necunoscuta. "
                f"Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST"
            )

            server_socket.sendto(response.encode('utf-8'), addr)
            print(f"[TRIMIS]  Catre {addr}: '{response}'")

        except KeyboardInterrupt:
            print("\n[SERVER] Oprire server...")
            break
        except Exception as e:
            print(f"[EROARE] {e}")

    server_socket.close()
    print("[SERVER] Socket inchis.")


if __name__ == '__main__':
    main()
