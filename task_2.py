
from trie import Trie

class Homework(Trie):
    def __init__(self):
        super().__init__()
        self.reverse_trie = Trie()  # Для ефективного пошуку суфіксів

    def put(self, word, value=None):
        super().put(word, value)                 # Додаємо слово у основний Trie
        self.reverse_trie.put(word[::-1], value) # Додаємо перевернуте слово у reverse_trie

    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise ValueError("Pattern must be a string")
        if pattern == "":
            return 0

        node = self.reverse_trie.root
        for char in reversed(pattern):
            if char not in node.children:
                return 0
            node = node.children[char]

        def count(node):
            total = 0
            if node.is_end:
                total += 1
            for child in node.children.values():
                total += count(child)
            return total

        return count(node)

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise ValueError("Prefix must be a string")
        if prefix == "":
            return False
        
        node = self.root
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        return True

if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів за суфіксом
    assert trie.count_words_with_suffix("e") == 1
    assert trie.count_words_with_suffix("ion") == 1
    assert trie.count_words_with_suffix("a") == 1
    assert trie.count_words_with_suffix("at") == 1

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True
    assert trie.has_prefix("ca") == True

    print("Всі тести пройдені!")
