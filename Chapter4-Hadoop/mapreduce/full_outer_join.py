from mrjob.job import MRJob


class MapReduceFullOuterJoin(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[0] not in ('FB2', 'FB3'):  # Skip the header rows
            return
        yield data[1], (data[0], line)  # Keep the ID column as key and (table, line) as value

    def reducer(self, key, values):
        first, second = [], []  # Create lists for the first and second files
        for table, line in values:  # Loop over value in values
            if table == 'FB2':
                first.append(line)  # Append the value of the first file into the first list
            else:
                second.append(line)  # Do the same for the second list
        if len(first) > 0:  # Check if the length of the first list is more than 0
            for value1 in first:  # Loop over the first list
                if len(second) > 0:  # Check if the length of the second list is more than 0
                    for value2 in second:  # Loop over the second list
                        yield None, value1 + ',' + value2
                else:  # If the length of the second list is 0
                    yield None, value1
        else:  # If the length of the first list is 0
            for value2 in second:  # Loop over the second list
                yield None, value2


if __name__ == '__main__':
    MapReduceFullOuterJoin.run()
