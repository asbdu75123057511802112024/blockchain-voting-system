import hashlib
import datetime


class Block:

    def __init__(self, index, timestamp, data, previous_hash):

        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.create_hash()


    def create_hash(self):

        block_string = str(self.index) + str(self.timestamp) + str(self.data) + str(self.previous_hash)

        return hashlib.sha256(block_string.encode()).hexdigest()



class Blockchain:

    def __init__(self):

        self.chain = [self.create_genesis_block()]


    def create_genesis_block(self):

        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")


    def get_last_block(self):

        return self.chain[-1]


    def add_block(self, data):

        previous_block = self.get_last_block()

        new_block = Block(
            index = previous_block.index + 1,
            timestamp = str(datetime.datetime.now()),
            data = data,
            previous_hash = previous_block.hash
        )

        self.chain.append(new_block)

        return new_block


    def is_chain_valid(self):

        for i in range(1, len(self.chain)):

            current_block = self.chain[i]
            previous_block = self.chain[i-1]

            if current_block.hash != current_block.create_hash():
                return False

            if current_block.previous_hash != previous_block.hash:
                return False

        return True