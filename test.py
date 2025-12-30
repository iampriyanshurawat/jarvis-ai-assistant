if __name__ == '__main__':
    
    L1 = []
    N = int(input())
    functions = []
    
    for i in range(N):
        
        functions.append(input())
    
    for func in functions:
    
        spFunc = func.split()
        
        if "insert" in func:
            L1.insert(int(spFunc[1]), int(spFunc[2]))
        
        elif "print" in func:
            print(L1)
        
        elif "remove" in func:
            L1.remove(int(spFunc[1]))
            
        elif "append" in func:
            L1.append(int(spFunc[1]))
            
        elif "sort" in func:
            L1.sort()
            
        elif "pop" in func:
            L1.pop()
            
        elif "reverse" in func:
            L1.sort(reverse = True)