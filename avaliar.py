from json import dumps
from modelo import avaliar
if __name__=="__main__":
    print(dumps(avaliar(),ensure_ascii=False,indent=2))
