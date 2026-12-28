from lib import *
from tests import recipes
from tests.case_data import edited, file_set
import functools
@functools.cache
def custom(*lines, base="B"):
    data = recipes.Data(files=edited(file_set(base), "changelog", recipes._appended(*lines), recipes._folder()))
    return H._run(data)
