#0-Dead, 1-Alive
class Cell:
    DEAD = 0
    ALIVE = 1
    def __init__(self, state=0):
        self.state = state
        self.next_state = state

    def compute_next_state(self, live_neighbors, birth_rules, survival_rules):
        #If the cell is alive
        if self.state == Cell.ALIVE:
            #Based on number of neighbors and survival rules determine next state
            if live_neighbors in survival_rules:
                self.next_state = Cell.ALIVE
            else:
                self.next_state = Cell.DEAD
        #If cell is dead
        else:
            if live_neighbors in birth_rules:
                self.next_state = Cell.ALIVE
            else:
                self.next_state = Cell.DEAD
    def advance(self):
        #Move cell to its next state
        self.state = self.next_state
    def is_alive(self):
        return self.state == Cell.ALIVE
    
    def switch(self):
        #If cell is switching from dead/alive
        if self.state == Cell.ALIVE:
            self.state = Cell.DEAD
        else: 
            self.state = Cell.ALIVE
    def __repr__(self):
        return f"Cell:({self.state})"
    

    

    