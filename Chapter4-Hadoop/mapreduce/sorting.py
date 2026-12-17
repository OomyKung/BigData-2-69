from mrjob.job import MRJob


class MapReduceSorting(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        num_reactions = int(data[3].strip())
        if num_reactions > 3000:  # Only reactions with more than 3000
            yield year, num_reactions  # Keep the year and number of reactions in memory

    def reducer(self, key, values):
        yield key, sorted(values)  # Show the key and the sorted list of values


if __name__ == '__main__':
    MapReduceSorting.run()
