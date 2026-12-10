from flask import Flask, render_template, session, request
from DBcm import UseDatabase, SQLError
import random

app = Flask(__name__)
app.secret_key = "moffdnanpampaugagnpavnoy8avnamnvaiuybhanpaiygbnagnaguijagbbiygagaeigb"


_GREY = "grey"
_BLACK = "black"
_RED = "red"
_BLUE = "blue"
_YELLOW = "yellow"
_GREEN = "green"
_ORANGE = "orange"

_COLOURS = [_RED, _BLUE, _YELLOW, _GREEN, _ORANGE, _BLACK]
_NUM_COLOURS = 6

db_login = {  "host": "localhost",
                "database": "c00313609",
                "user": "user",
                "password": "password"  }


def add_player():
    with UseDatabase(db_login) as db:
        db.execute( "SELECT id FROM players WHERE handle = %s", (session["name"],))
        player = db.fetchone()
        
        if player: 
            session["playerID"] = (str)(player[0])
            print(session["playerID"])
            return

        db.execute( "INSERT INTO players (handle) VALUES (%s)", (session["name"],))
        db.execute( "SELECT id FROM players WHERE handle = %s", (session["name"],))
        player = db.fetchone()
        session["playerID"] = (str)(player[0])
        print(session["playerID"])


def save_score():
    with UseDatabase(db_login) as db:
        db.execute( "INSERT INTO scores (playerID, score) VALUES (%s, %s) ", ( session["playerID"], session["score"] ) )


@app.get("/")
@app.get("/home")
@app.get("/gamestart")
def start_game():
    
    return render_template(
    "gamestart.html"
    )



@app.post("/home")
def display_home():
    session["name"] = request.form["the_name"]
    add_player()
    
    return render_template(
    "home.html"
    )


@app.get("/grid/<row>/<col>")
def init_the_grid(row, col):
    session["count"] = 0
    session["activeBlock"] = [None,None]
    session["activeColour"] = None
    session["gameOver"] = False
    session["blocksProcessed"] = 0
    session["scoreMultiplier"] = 1
    session["dropBlock"] = False
    session["score"] = 0
    
    session["rows"] = int(row)
    session["cols"] = int(col)
    session["grid"] = [[_GREY for i in range(session["rows"])] for i in range(session["cols"])]

    return render_template(
        "grid.html",
        rowcount=session["rows"],
        colcount=session["cols"],
        grid = session["grid"]
    )


@app.post("/keypress")
def which_key_pressed():
    key_pressed = request.form["keyPressed"]
    if key_pressed == "ArrowLeft":
        move_left()
    elif key_pressed == "ArrowRight":
        move_right()
    
    return render_template(
        "grid.html",
        rowcount=session["rows"],
        colcount=session["cols"],
        grid = session["grid"],
        gameover = session["gameOver"], 
        message = calculate_time()
    )



# SHOULD BE RUN EVERY SECOND
@app.post("/update_grid")
def update_grid():

    if session["gameOver"]:
        return render_template(
        "grid.html",
        rowcount=session["rows"],
        colcount=session["cols"],
        grid = session["grid"],
        gameover = session["gameOver"],
        message = calculate_time()
    )


    if not session["dropBlock"]:
        session["dropBlock"] = True

        return render_template(
        "grid.html",
        rowcount=session["rows"],
        colcount=session["cols"],
        grid = session["grid"],
        gameover = session["gameOver"],
        message = calculate_time()
    )



    if (session["activeBlock"][0] == None):
        session["activeBlock"][0] = 0
        session["activeBlock"][1] = random.randint(0,session["cols"]-1)
        session["activeColour"] = _COLOURS[random.randint(0, _NUM_COLOURS-1)]
        #activeBlock[1] = 2
        
        if (session["grid"][session["activeBlock"][1]][0]) != _GREY: 
            session["gameOver"] = True
        else:
            session["grid"][session["activeBlock"][1]][session["activeBlock"][0]] = session["activeColour"]

        return render_template(
            "grid.html",
            rowcount=session["rows"],
            colcount=session["cols"],
            grid = session["grid"],
            gameover = session["gameOver"],
            message = calculate_time()
        )

    
    
    rowToPass = session["activeBlock"][0]
    session["blocksProcessed"] += 1

    #drop block one level down
    if session["activeBlock"][0] + 1 == session["rows"]: #last row
        session["activeBlock"][0] = None
    elif session["grid"][session["activeBlock"][1]][session["activeBlock"][0]+1] != _GREY:  # there's block below
        session["activeBlock"][0] = None
    else:
        session["grid"][session["activeBlock"][1]][session["activeBlock"][0]] = _GREY
        session["activeBlock"][0] += 1
        session["grid"][session["activeBlock"][1]][session["activeBlock"][0]] = session["activeColour"]
        
        

    def isRowFilled(t_grid, t_currentRow, t_maxCols):
        colCount = 0;

        for col in t_grid:
            if col[t_currentRow] != _GREY:
                colCount += 1;

        if colCount == t_maxCols:
            return True
        else:
            return False   
            
            
    def clearRow(t_grid, t_currentRow, t_maxCols):
        for row in range(t_currentRow, 0, -1):
            for col in range(t_maxCols):
                t_grid[col][row] = t_grid[col][row - 1]
        for col in range(t_maxCols):
            t_grid[col][0] = _GREY
        return t_grid

        
    if isRowFilled(session["grid"], rowToPass, session["cols"]):
        session["grid"] = clearRow(session["grid"], rowToPass, session["cols"])


    
        
  
    grid = session["grid"]
    print(grid)

    return render_template(
        "grid.html",
        rowcount=session["rows"],
        colcount=session["cols"],
        grid = session["grid"],
        gameover = session["gameOver"],
        message = calculate_time()
    )
    
    
def calculate_time():
    session["count"] = session["count"] + 1
    # Format the elapsed time - MY CODE
    minutes, seconds = divmod(session["count"], 60)
    hours, minutes = divmod(minutes, 60)
    
    #g_score = (int)(((hours * 3600) + (minutes * 60) + (seconds * 0.5)) + g_numBlocksProcessed) * g_scoreMultiplier
    
    message = f"You have played for {hours:02.0f}:{minutes:02.0f}:{seconds:05.2f}"# and recieved a score of {g_score}"
    
    return message


def move_left():
    session["count"] = session["count"] - 1
    
    if session["activeBlock"][0] == None:
        return
    if session["activeBlock"][1] - 1 >= 0:
        if session["grid"][((session["activeBlock"][1]) - 1)][session["activeBlock"][0]] == _GREY:
            session["grid"][session["activeBlock"][1]][session["activeBlock"][0]] = _GREY
            session["activeBlock"][1] -= 1
            session["grid"][session["activeBlock"][1]][session["activeBlock"][0]] = session["activeColour"]
    
    
def move_right():
    session["count"] = session["count"] - 1
    
    if session["activeBlock"][0] == None:
        return
    if session["activeBlock"][1] + 1 <= session["cols"] - 1:
        if session["grid"][((session["activeBlock"][1]) + 1)][session["activeBlock"][0]] == _GREY:
            session["grid"][(session["activeBlock"][1])][(session["activeBlock"][0])] = _GREY
            session["activeBlock"][1] += 1
            session["grid"][(session["activeBlock"][1])][(session["activeBlock"][0])] = session["activeColour"]




@app.get("/gameOver")
def display_game_over():
    
    minutes, seconds = divmod(session["count"], 60)
    hours, minutes = divmod(minutes, 60)
    
    session["score"] = (int)(((hours * 3600) + (minutes * 60) + (seconds * 0.5)) + session["blocksProcessed"]) * session["scoreMultiplier"]
    save_score()

    return render_template(
        "data.html",
        name=session["name"],
        score=session["score"],
    )


# Database stuff:

@app.get("/topten")
def topten():
    with UseDatabase(db_login) as db:
        db.execute( "SELECT p.id, p.handle, s.score FROM players as p, scores as s WHERE p.id = s.playerID ORDER BY s.score DESC limit 10")
        results = db.fetchall()

    return render_template( 
        "topten.html",
        table = results,
    )


@app.get("/playernames")
def playerboard():
    with UseDatabase(db_login) as db:
        db.execute( "SELECT handle FROM players")
        results = db.fetchall()
    
    return render_template( 
        "playernames.html",
        table = results,
    )
        
        

@app.get("/playerboard/<name>")
def changePlayerboard(name):
   
    with UseDatabase(db_login) as db:
        db.execute( "SELECT p.id, p.handle, s.score FROM players as p, scores as s WHERE p.id = s.playerID AND p.handle = %s ", (name,))
        results = db.fetchall()
    
    return render_template( 
        "playerboard.html",
        table = results,
    )


if __name__ == "__main__":
    app.run(debug=True)
