"""All MapReduce patterns from the Hadoop slides in one file.

Usage:  python all_in_one.py <job> <input file(s)>
Jobs:   count, average, maxmin, topn, filter, distinct, binning, inverted_index,
        sorting, inner_join, left_join, right_join, full_join
Example: python all_in_one.py count fb_live_thailand.csv
         python all_in_one.py inner_join fb_live_thailand2.csv fb_live_thailand3.csv

Single-file input columns (fb_live_thailand.csv): data[1] = status_type,
data[2] = status_published ("M/D/YYYY H:MM"), data[3] = num_reactions.
Join inputs (fb_live_thailand2/3.csv): data[0] = Table (FB2/FB3), data[1] = status_id.
"""
import os
import sys

from mrjob.job import MRJob
from mrjob.step import MRStep


# ---------------------------------------------------------------- Count
class MapReduceCount(MRJob):
    def mapper(self, _, line):
        data = line.split(',')
        status_type = data[1].strip()
        if status_type == 'status_type':  # Skip the header row
            return
        if status_type == 'photo':
            yield 'Photo', 1
        elif status_type == 'video':
            yield 'Video', 1
        elif status_type == 'link':
            yield 'Link', 1
        elif status_type == 'status':
            yield 'Status', 1
        else:
            yield 'Other', 1

    def reducer(self, key, value):
        yield key, sum(value)


# ------------------------------------------------------------- Average
class MapReduceAverage(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        status_type = data[1].strip()  # Get the status type
        num_likes = data[3].strip()  # Get the number of reactions
        if status_type == 'status_type':  # Skip the header row
            return
        yield status_type, float(num_likes)

    def reducer(self, key, values):
        lval = list(values)  # Create a list
        yield key, round(sum(lval) / len(lval), 2)  # Calculate average


# ------------------------------------------------------------- Max/Min
class MapReduceMaxMin(MRJob):
    def mapper(self, _, line):
        data = line.split(',')
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        yield (year, status_type), 1  # (year, status type) as key, 1 as value

    def reducer_count(self, key, values):
        yield key[0], (sum(values), key[1])  # Count each status type per year

    def reducer_max_min(self, key, values):
        # Both come from the same list: a separate min step after the max step
        # would only see the max (one value per year) and just return it again.
        values = list(values)
        yield key, {'max': max(values), 'min': min(values)}  # (count, status type) per year

    def steps(self):  # Run reducer_count first, then reducer_max_min
        return [MRStep(mapper=self.mapper, reducer=self.reducer_count),
                MRStep(reducer=self.reducer_max_min)]


# --------------------------------------------------------------- Top-N
class MapReduceTopN(MRJob):
    N = 3  # Define N

    def mapper(self, _, line):
        data = line.split(',')
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        yield (year, status_type), 1

    def reducer_count(self, key, values):
        yield key[0], (sum(values), key[1])  # Count each status type per year

    def reducer_topN(self, key, values):
        yield key, sorted(values, reverse=True)[:self.N]  # Sort values, get topN

    def steps(self):
        return [MRStep(mapper=self.mapper, reducer=self.reducer_count),
                MRStep(reducer=self.reducer_topN)]


# -------------------------------------------------------------- Filter
class MapReduceFilter(MRJob):  # Map only, no reducer needed
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        num_reactions = int(data[3].strip())  # Get the number of reactions
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        if year == '2018' and num_reactions > 2000:  # Check year and reactions
            yield status_type, num_reactions


# ------------------------------------------------------------ Distinct
class MapReduceDistinct(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        date = data[2].strip().split()[0]  # Get the date "M/D/YYYY"
        year = date.split('/')[2]  # Get the year
        if year == '2018':  # Check the year
            yield date, None  # Keep the date

    def reducer(self, key, values):
        yield key, None  # Show the result grouped by key


# ------------------------------------------------------------- Binning
class MapReduceBinning(MRJob):  # Map only, no reducer needed
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        if year == '2018':  # Check the year
            yield status_type, line  # Keep status type and the record


# ------------------------------------------------------ Inverted index
class MapReduceInvertedIndex(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        num_reactions = int(data[3].strip())  # Get the number of reactions
        yield status_type, num_reactions

    def reducer(self, key, values):
        lval = []  # Create a list
        for value in values:
            lval.append(value)  # Append value into the list
        yield key, lval  # Show the key and the list of values


# ------------------------------------------------------------- Sorting
class MapReduceSorting(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        num_reactions = int(data[3].strip())
        if num_reactions > 3000:  # Only reactions with more than 3000
            yield year, num_reactions

    def reducer(self, key, values):
        yield key, sorted(values)  # Show the key and the sorted list of values


# --------------------------------------------------------------- Joins
# All joins share the same mapper: ID column as key, (table, line) as value.
# Reducers differ only in which side(s) are kept when there is no match.
class JoinBase(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[0] not in ('FB2', 'FB3'):  # Skip the header rows
            return
        yield data[1], (data[0], line)

    @staticmethod
    def split_sides(values):
        first, second = [], []  # Lists for the first (FB2) and second (FB3) files
        for table, line in values:
            (first if table == 'FB2' else second).append(line)
        return first, second


class MapReduceInnerJoin(JoinBase):  # Only IDs present in both files
    def reducer(self, key, values):
        first, second = self.split_sides(values)
        for value1 in first:
            for value2 in second:
                yield None, value1 + ',' + value2


class MapReduceLeftOuterJoin(JoinBase):  # All of the first file
    def reducer(self, key, values):
        first, second = self.split_sides(values)
        for value1 in first:
            if len(second) > 0:
                for value2 in second:
                    yield None, value1 + ',' + value2
            else:  # No match in the second file
                yield None, value1


class MapReduceRightOuterJoin(JoinBase):  # All of the second file
    def reducer(self, key, values):
        first, second = self.split_sides(values)
        for value2 in second:
            if len(first) > 0:
                for value1 in first:
                    yield None, value2 + ',' + value1
            else:  # No match in the first file
                yield None, value2


class MapReduceFullOuterJoin(JoinBase):  # All of both files
    def reducer(self, key, values):
        first, second = self.split_sides(values)
        if len(first) > 0:
            for value1 in first:
                if len(second) > 0:
                    for value2 in second:
                        yield None, value1 + ',' + value2
                else:
                    yield None, value1
        else:
            for value2 in second:
                yield None, value2


# ------------------------------------------------------------ Selector
JOBS = {
    'count': MapReduceCount, 'average': MapReduceAverage, 'maxmin': MapReduceMaxMin,
    'topn': MapReduceTopN, 'filter': MapReduceFilter, 'distinct': MapReduceDistinct,
    'binning': MapReduceBinning, 'inverted_index': MapReduceInvertedIndex,
    'sorting': MapReduceSorting, 'inner_join': MapReduceInnerJoin,
    'left_join': MapReduceLeftOuterJoin, 'right_join': MapReduceRightOuterJoin,
    'full_join': MapReduceFullOuterJoin,
}

if __name__ == '__main__':
    # The env var lets mrjob's sub-processes (which re-run this script) find the job.
    name = os.environ.get('MR_JOB')
    if len(sys.argv) > 1 and sys.argv[1] in JOBS:
        name = sys.argv.pop(1)
        os.environ['MR_JOB'] = name
    if name not in JOBS:
        sys.exit(__doc__)
    JOBS[name].run()
