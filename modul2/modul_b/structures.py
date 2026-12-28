
from __future__ import annotations

from typing import Optional


# Fungsi: Node linked list.
class LinkedNode:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(self, data: int, next: Optional[LinkedNode] = None) -> None:
        self.data: int = data
        self.next: Optional[LinkedNode] = next

    # Fungsi: Representasi teks objek untuk debugging.
    def __repr__(self) -> str:
        return f"LinkedNode({self.data})"


# Fungsi: Antrean (FIFO) berbasis linked list.
class Queue:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(self) -> None:
        self._front: Optional[LinkedNode] = None
        self._rear: Optional[LinkedNode] = None
        self._size: int = 0

    # Fungsi: Properti jumlah elemen.
    @property
    def size(self) -> int:
        return self._size

    # Fungsi: Mengecek apakah kosong.
    def is_empty(self) -> bool:
        return self._size == 0

    # Fungsi: Menambah elemen ke belakang antrean.
    def enqueue(self, data: int) -> None:
        new_node = LinkedNode(data)
        if self._rear is None:
            self._front = new_node
            self._rear = new_node
        else:
            self._rear.next = new_node
            self._rear = new_node
        self._size += 1

    # Fungsi: Mengambil elemen dari depan antrean.
    def dequeue(self) -> int:
        if self._front is None:
            raise IndexError("Queue kosong: tidak dapat melakukan dequeue.")
        value = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return value


# Fungsi: Tumpukan (LIFO) berbasis linked list.
class Stack:

    # Fungsi: Menginisialisasi objek dengan parameter awal.
    def __init__(self) -> None:
        self._top: Optional[LinkedNode] = None
        self._size: int = 0

    # Fungsi: Properti jumlah elemen.
    @property
    def size(self) -> int:
        return self._size

    # Fungsi: Mengecek apakah kosong.
    def is_empty(self) -> bool:
        return self._size == 0

    # Fungsi: Menambah elemen ke puncak stack.
    def push(self, data: int) -> None:
        new_node = LinkedNode(data, next=self._top)
        self._top = new_node
        self._size += 1

    # Fungsi: Mengambil elemen dari puncak stack.
    def pop(self) -> int:
        if self._top is None:
            raise IndexError("Stack kosong: tidak dapat melakukan pop.")
        value = self._top.data
        self._top = self._top.next
        self._size -= 1
        return value
