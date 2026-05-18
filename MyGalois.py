class GF:
    p:int
    n:int
    irre:int
    pn:int
    log_table:list
    def __init__(self, p, n, irre):
        self.p = p
        self.n = n
        self.irre = irre
        self.pn = pow(p,n)
        self.log_table = self.log_table_list_gen()

    def log_table_list_gen(self) -> list:
        log_table_list = list()
        for i in range(self.pn):
            if i == 0:
                log_table_list.append(1)
                continue
            if log_table_list[i-1] * self.p < self.pn:
                log_table_list.append(log_table_list[i-1] * self.p)
            else:
                log_table_list.append((log_table_list[i-1] * self.p) ^ self.irre)
        return log_table_list


def log(index: int, GF: GF) -> int:
    return GF.log_table[index]

def log_list(antilog_list: list, GF: GF) -> list:
    log_list = list()
    for n in range(len(antilog_list)):
        log_list.append(log(antilog_list[n], GF))
    return log_list

def antilog(num: int, GF: GF) -> int:

    return GF.log_table.index(num)

def antilog_list(log_list: list, GF: GF) -> list:
    antilog_list = list()
    for n in range(len(log_list)):
        antilog_list.append(antilog(log_list[n], GF))
    return antilog_list

def multiplication(n1: int, n2: int, GF: GF) -> int:
    return 0 if n1==0 or n2==0 else log((antilog(n1, GF) + antilog(n2, GF)) % (GF.pn - 1), GF)
 
def poly_division(dividend: list, divisor: list, GF: GF) -> list:
    while len(dividend) > len(divisor)-1:
        lead_coefficient = dividend[0]
        for n in range(len(divisor)):
            dividend[n] = my_sum(dividend[n], multiplication(divisor[n], lead_coefficient, GF) )
        dividend.pop(0)
    return dividend

def my_sum(n1: int, n2: int):
    return n1 ^ n2

def poly_multiplication(poly1: list, poly2: list, GF: GF) -> list[int]:
    b = list(poly1)
    a = list(poly2)

    maximum = max(len(b), len(a))

    while maximum-len(a) > 0:
        a.insert(0,0)
    while maximum-len(b) > 0:
        b.insert(0,0)

    mults = list(list(0 for _ in range(maximum)) for _ in range(maximum))

    for i in range(maximum):
        for j in range(maximum):
            mults[i][j] = multiplication(a[i], b[j], GF)
        if i != 0:
            for _ in range(i):
                mults[i].insert(0,0)
        
        if i != maximum-1:
            mults[i].extend(0 for _ in range(maximum-1-i))
            
    result = list(0 for _ in range(len(mults[i])))
    for i in range(len(mults)):
        for j in range(len(mults[i])):
            result[j] = my_sum(result[j], mults[i][j])

    while result[0] == 0:
        result.pop(0)

    return result



def main():
    GF256 = GF(2,8,285)
    

if __name__ == "__main__":
    main()