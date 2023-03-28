# defining this class in order to be able to read the actions from simulator
import subprocess
import pickle
import sys
import csv
import os
import time

def timeit(method):
    def timed(*args, **kw):
        ts = time.time()
        result = method(*args, **kw)
        te = time.time()
        if 'log_time' in kw:
            name = kw.get('log_name', method.__name__.upper())
            kw['log_time'][name] = int((te - ts) * 1000)
        else:
            print ('\t%2.2f ms \t %r' % \
                  ((te - ts) * 1000, method.__name__))
        return result
    return timed

def shell(command, printOut=True):
    """
    Run shell commands in Linux, decide if printing or not the output in console

    Parameters
    ----------
    command: text command
    printOut: decide if print output or not

    Returns
    -------
    None

    """
    if printOut == False:
        proc = subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        proc.wait(timeout=None)
    else:
        proc = subprocess.Popen(command, shell=True)
        proc.wait(timeout=None)

def read_pickle(fname):
    """
    Read pickle files

    Parameters
    ----------
    fname: file name

    Returns
    -------
    pickled object

    """
    with open(fname, 'rb') as handle:
        return pickle.load(handle)

def write_pickle(obj, fname):
    """
    Write pickle files

    Parameters
    ----------
    fname: file name

    Returns
    -------
    None

    """
    pickle.dump( obj , open( fname, "wb" ) )


def Merge(dict1, dict2):
    """
    Merge two dictionaries

    Parameters
    ----------
    fname: dictionaries 1 and 2

    Returns
    -------
    Merged dictionary

    """
    res = {**dict1, **dict2}
    return res

def column(matrix, i):
    return [row[i] for row in matrix]

def rounded_list(list_, decimals):
    return [round(x,decimals) for x in list_]

class progressBar:
    def __init__(self, toolbar_width):
        self.toolbar_width = toolbar_width

    def set(self):
        # setup toolbar
        print("\nProgress:")
        sys.stdout.write("[%s]" % (" " * self.toolbar_width))
        sys.stdout.flush()
        sys.stdout.write("\b" * (self.toolbar_width+1)) # return to start of line, after '['

    def tic(self):
        sys.stdout.write("-")
        sys.stdout.flush()

    def finish(slef):
        sys.stdout.write("]\n")


def find_key(input_dict, value):
    """
    Find the keys in a dict with a specific value

    Parameters
    ----------
    traces: dictionary and the target value

    Returns
    -------
    A list of keys with the value

    """
    return [k for k, v in input_dict.items() if v==value]


def mkdir_(dir):
    if not os.path.exists(dir):
        os.makedirs(dir)

def print_table(list_of_lists, headers, decimals=2):
    '''Prints formatted data on columns of given width.'''

    numElem = []
    for list_ in list_of_lists:
        numElem.append(len(list_))

    assert (len(set(numElem))==1), "Lists sizes don't match!"

    data = []
    for i in range(numElem[0]):
        for list_ in list_of_lists:
            data.append(round(list_[i], decimals))

    wide = max(len(word) for word in headers) +1  # padding
    cols = len(list_of_lists)
    n, r = divmod(len(data), cols)


    pat = '{{:{}}}'.format(wide)
    line = '\n'.join(pat * cols for _ in range(n))
    last_line = pat * r
    print("-" * (wide*cols))
    print("".join(word.rjust(wide) for word in headers))
    print("-" * (wide*cols))
    print(line.format(*data))
    print(last_line.format(*data[n*cols:]))
    print("-" * (wide*cols))

def write_csv(list_of_lists, fname):
    for row_index, list in enumerate(list_of_lists):
        for column_index, string in enumerate(list):
            list_of_lists[row_index][column_index] = list_of_lists[row_index][column_index]

    with open(fname, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(list_of_lists)

def write_file(string, fname):
    f = open(fname, 'w')
    f.write(string)
    f.close()

def pyDict2jsDict(dict_, name):
    string = "var " + name + " = \n" + str(dict_) + ";\n\n"
    return string

def invert_dict(dict_):
    return  dict([[v,k] for k,v in dict_.items()])