import ctypes
import os
import struct
import sys

# Имитация кучи
heap = {}
heap_index = 0

def win():
    """Функция, которую нужно вызвать для победы."""
    try:
        with open('flag.txt', 'r') as f:
            print(f"\n{'='*50}")
            print(f"🎉 CONGRATULATIONS! 🎉")
            print(f"{'='*50}")
            print(f"FLAG: {f.read()}")
            print(f"{'='*50}\n")
    except:
        print("Couldn't read flag.txt.")
    exit(0)

def dummy_function():
    """Функция-заглушка, на которую изначально указывает callback."""
    print("Default callback called. Nothing interesting here...")

# Определяем структуру с помощью ctypes
class MemoChunk(ctypes.Structure):
    _fields_ = [
        ('data', ctypes.c_char * 32),   # Поле с данными
        ('callback', ctypes.c_void_p)   # Указатель на функцию (цель атаки!)
    ]

def create_memo(data):
    """Выделяет 'память' и записывает туда данные."""
    global heap_index
    chunk = MemoChunk()
    
    # Обрезаем или дополняем данные до 32 байт
    if len(data) > 32:
        data = data[:32]
    chunk.data = data.ljust(32, b'\x00')
    
    # Имитируем нормальный указатель на функцию (на dummy_function)
    chunk.callback = ctypes.cast(ctypes.CFUNCTYPE(None)(dummy_function), ctypes.c_void_p).value
    
    heap[heap_index] = {
        'chunk': chunk,
        'freed': False
    }
    heap_index += 1
    return heap_index - 1

def free_memo(index):
    """Освобождает 'память' по индексу. (УЯЗВИМАЯ ВЕРСИЯ)"""
    if index in heap:  # УБИРАЕМ ПРОВЕРКУ `and not heap[index]['freed']`
        heap[index]['freed'] = True
        print(f"Chunk {index} freed.", flush=True)
    else:
        print("Invalid index.", flush=True)

def read_memo(index):
    """Читает данные из 'памяти' по индексу."""
    if index in heap:
        chunk = heap[index]['chunk']
        print(f"Index: {index}", flush=True)
        print(f"Freed: {heap[index]['freed']}", flush=True)
        print(f"Data: {chunk.data}", flush=True)
        print(f"Callback pointer: {hex(chunk.callback)}", flush=True)
        return chunk.data
    else:
        print("Invalid index.", flush=True)
        return b""

def call_callback(index):
    """Вызывает callback функцию для заданного chunk."""
    if index in heap:
        chunk = heap[index]['chunk']
        callback_addr = chunk.callback
        print(f"Calling callback at {hex(callback_addr)}...", flush=True)
        try:
            # Преобразуем адрес обратно в функцию и вызываем её
            callback_func = ctypes.CFUNCTYPE(None)(callback_addr)
            callback_func()
        except Exception as e:
            print(f"Error calling callback: {e}", flush=True)
    else:
        print("Invalid index.", flush=True)

def write_memo(index, data):
    """Перезаписывает данные в существующем chunk (используется для эксплойта)."""
    if index in heap:
        chunk = heap[index]['chunk']
        
        # Парсим входные данные: первые 32 байта - data, следующие 8 - callback pointer
        if len(data) >= 32:
            chunk.data = data[:32]
        if len(data) >= 40:  # 32 байта данных + 8 байт указателя (64-bit)
            # Извлекаем указатель из данных
            ptr_bytes = data[32:40]
            # Преобразуем байты в адрес (little-endian для x64)
            new_callback = struct.unpack('<Q', ptr_bytes)[0]
            chunk.callback = new_callback
            print(f"Callback pointer overwritten to: {hex(new_callback)}", flush=True)
        print(f"Chunk {index} data updated.", flush=True)
    else:
        print("Invalid index.", flush=True)

def main():
    # Выводим адрес функции win для упрощения эксплуатации
    win_addr = ctypes.cast(ctypes.CFUNCTYPE(None)(win), ctypes.c_void_p).value
    print("="*60, flush=True)
    print("  Welcome to the PyDoubleFree Memory Manager!", flush=True)
    print("="*60, flush=True)
    print(f"[DEBUG] win function is at: {hex(win_addr)}", flush=True)
    print("="*60, flush=True)
    
    while True:
        print("\n--- Menu ---", flush=True)
        print("1. Create memo", flush=True)
        print("2. Free memo", flush=True)
        print("3. Read memo", flush=True)
        print("4. Write memo", flush=True)
        print("5. Call callback", flush=True)
        print("6. Exit", flush=True)
        choice = input("> ").strip()
        
        if choice == '1':
            # Логика создания
            try:
                data = input("Enter data: ").encode()
                index = create_memo(data)
                print(f"Memo created at index {index}", flush=True)
            except Exception as e:
                print(f"Error: {e}", flush=True)
                
        elif choice == '2':
            # Логика освобождения
            try:
                index = int(input("Enter index to free: "))
                free_memo(index)
            except ValueError:
                print("Invalid input!", flush=True)
                
        elif choice == '3':
            # Логика чтения
            try:
                index = int(input("Enter index to read: "))
                read_memo(index)
            except ValueError:
                print("Invalid input!", flush=True)
                
        elif choice == '4':
            # Логика перезаписи (для эксплойта)
            try:
                index = int(input("Enter index to write: "))
                data_hex = input("Enter data in hex (e.g., 414141...): ").strip()
                data = bytes.fromhex(data_hex)
                write_memo(index, data)
            except ValueError as e:
                print(f"Invalid input! {e}", flush=True)
                
        elif choice == '5':
            # Вызов callback
            try:
                index = int(input("Enter index to call callback: "))
                call_callback(index)
            except ValueError:
                print("Invalid input!", flush=True)
                
        elif choice == '6':
            print("Goodbye!", flush=True)
            break
        else:
            print("Invalid choice!", flush=True)

if __name__ == "__main__":
    main()
