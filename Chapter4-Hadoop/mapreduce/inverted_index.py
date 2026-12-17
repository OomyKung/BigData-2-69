from mrjob.job import MRJob


class MapReduceInvertedIndex(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        num_reactions = int(data[3].strip())  # Get the number of reactions
        yield status_type, num_reactions  # Keep status and number of reactions in memory

    def reducer(self, key, values):
        lval = []  # Create a list
        for value in values:
            lval.append(value)  # Append value into the created list
        yield key, lval  # Show the key and the list of values


if __name__ == '__main__':
    MapReduceInvertedIndex.run()
