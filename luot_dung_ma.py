"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        self._remaining = {}
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        code = normalize(code)
        if code in self._remaining:
            return f"Mã đã tồn tại: {code}"
        if isinstance(max_uses, bool) or not isinstance(max_uses, int) or max_uses <= 0:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[code] = max_uses
        return f"Đã thêm mã {code} ({max_uses} lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        customer = normalize(customer)
        code = normalize(code)
        if code not in self._remaining:
            return f"Mã không tồn tại: {code}"
        if (customer, code) in self._used:
            return f"{customer} đã dùng mã {code}"
        if self._remaining[code] == 0:
            return f"Mã {code} đã hết lượt"
        self._remaining[code] -= 1
        self._used.add((customer, code))
        return f"Áp dụng {code} cho {customer} (còn {self._remaining[code]} lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        return self._remaining.get(normalize(code), -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
