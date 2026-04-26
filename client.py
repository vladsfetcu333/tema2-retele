import socket

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 9999
BUFFER_SIZE = 1024
TIMEOUT     = 5

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.settimeout(TIMEOUT)


def send_command(message: str) -> str:
    try:
        client_socket.sendto(message.encode('utf-8'), (SERVER_HOST, SERVER_PORT))
        raw, _ = client_socket.recvfrom(BUFFER_SIZE)
        return raw.decode('utf-8')
    except socket.timeout:
        return "EROARE: Serverul nu raspunde (timeout)."
    except Exception as e:
        return f"EROARE: {e}"


def print_help():
    print("=" * 55)
    print("  CLIENT UDP - Seminar 9")
    print("=" * 55)
    print("  Comenzi disponibile:")
    print("    CONNECT              - conectare la server")
    print("    DISCONNECT           - deconectare de la server")
    print("    PUBLISH <mesaj>      - publicare mesaj")
    print("    DELETE <id>          - stergere mesaj dupa ID")
    print("    LIST                 - afisare toate mesajele")
    print("    EXIT                 - inchidere client")
    print("=" * 55)
    print()


def main():
    connected = False
    print_help()

    while True:
        try:
            entry = input(">> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nInchidere client...")
            break

        if not entry:
            continue

        parts   = entry.split(' ', 1)
        command = parts[0].upper()
        arg     = parts[1] if len(parts) > 1 else ''

        if command == 'EXIT':
            print("Inchidere client...")
            break

        elif command == 'CONNECT':
            response = send_command(entry)
            print(response)
            if response.startswith("OK"):
                connected = True

        elif command == 'DISCONNECT':
            response = send_command(entry)
            print(response)
            if response.startswith("OK"):
                connected = False

        elif command == 'PUBLISH':
            if not connected:
                print("EROARE: Nu esti conectat la server.")
                continue
            if not arg.strip():
                print("EROARE: Trebuie sa scrii un mesaj dupa PUBLISH.")
                continue
            print(send_command(entry))

        elif command == 'DELETE':
            if not connected:
                print("EROARE: Nu esti conectat la server.")
                continue
            if not arg.strip():
                print("EROARE: Trebuie sa specifici ID-ul mesajului.")
                continue
            if not arg.strip().isdigit():
                print("EROARE: ID-ul mesajului trebuie sa fie un numar intreg.")
                continue
            print(send_command(entry))

        elif command == 'LIST':
            if not connected:
                print("EROARE: Nu esti conectat la server.")
                continue
            print(send_command(entry))

        else:
            print(f"Comanda '{command}' nu este recunoscuta de client.")
            print("Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST, EXIT")

    client_socket.close()
    print("Socket inchis. La revedere!")


if __name__ == '__main__':
    main()
