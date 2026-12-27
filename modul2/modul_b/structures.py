"""Struktur data bantu berbasis Singly Linked List (from scratch) untuk Modul B."""

from __future__ import annotations

from typing import Optional


class LinkedNode:
    """Simpul tunggal untuk struktur data Linked List (Queue dan Stack).

    Attributes:
        data: Nilai integer yang disimpan (umumnya indeks vertex graf).
        next: Referensi ke simpul berikutnya dalam rantai linked list.
    """

    def __init__(self, data: int, next: Optional[LinkedNode] = None) -> None:
        """Inisialisasi simpul linked list baru.

        Args:
            data: Nilai integer yang disimpan pada simpul.
            next: Simpul berikutnya, default None.
        """
        self.data: int = data
        self.next: Optional[LinkedNode] = next

    def __repr__(self) -> str:
        """Representasi teks singkat dari LinkedNode."""
        return f"LinkedNode({self.data})"


class Queue:
    """Implementasi antrean FIFO (First-In First-Out) berbasis Linked List."""

    def __init__(self) -> None:
        """Inisialisasi antrean kosong."""
        self._front: Optional[LinkedNode] = None
        self._rear: Optional[LinkedNode] = None
        self._size: int = 0

    @property
    def size(self) -> int:
        """Jumlah elemen saat ini di dalam antrean."""
        return self._size

    def is_empty(self) -> bool:
        """Memeriksa apakah antrean kosong.

        Returns:
            True jika tidak ada elemen, False jika sebaliknya.
        """
        return self._size == 0

    def enqueue(self, data: int) -> None:
        """Menambahkan elemen ke bagian belakang antrean.

        Args:
            data: Nilai integer yang dimasukkan ke antrean.
        """
        new_node = LinkedNode(data)
        if self._rear is None:
            self._front = new_node
            self._rear = new_node
        else:
            self._rear.next = new_node
            self._rear = new_node
        self._size += 1

    def dequeue(self) -> int:
        """Mengeluarkan dan mengembalikan elemen dari depan antrean.

        Returns:
            Nilai integer yang berada di posisi paling depan.

        Raises:
            IndexError: Jika dequeue dipanggil saat antrean kosong.
        """
        if self._front is None:
            raise IndexError("Queue kosong: tidak dapat melakukan dequeue.")
        value = self._front.data
        self._front = self._front.next
        if self._front is None:
            self._rear = None
        self._size -= 1
        return value


class Stack:
    """Implementasi tumpukan LIFO (Last-In First-Out) berbasis Linked List."""

    def __init__(self) -> None:
        """Inisialisasi tumpukan kosong."""
        self._top: Optional[LinkedNode] = None
        self._size: int = 0

    @property
    def size(self) -> int:
        """Jumlah elemen saat ini di dalam tumpukan."""
        return self._size

    def is_empty(self) -> bool:
        """Memeriksa apakah tumpukan kosong.

        Returns:
            True jika tidak ada elemen, False jika sebaliknya.
        """
        return self._size == 0

    def push(self, data: int) -> None:
        """Menambahkan elemen ke puncak tumpukan.

        Args:
            data: Nilai integer yang dimasukkan ke tumpukan.
        """
        new_node = LinkedNode(data, next=self._top)
        self._top = new_node
        self._size += 1

    def pop(self) -> int:
        """Mengeluarkan dan mengembalikan elemen dari puncak tumpukan.

        Returns:
            Nilai integer yang berada di puncak tumpukan.

        Raises:
            IndexError: Jika pop dipanggil saat tumpukan kosong.
        """
        if self._top is None:
            raise IndexError("Stack kosong: tidak dapat melakukan pop.")
        value = self._top.data
        self._top = self._top.next
        self._size -= 1
        return value
