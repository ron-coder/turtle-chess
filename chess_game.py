'''description: this rorgram rereates the timeless game "chess" using turtle graphics and interactive clicking for ease of use,
 the game calculates checks and checkmates for the user and with minimal changes to the code can be color customized,
and allows speific rules like castling and en passant.'''
''' board pixel size is 1430 by 890 '''
'''there is:
 draw by mutual-agreement,
  draw by insufficient material,
 draw by 75 move rule,
 draw by three fold repitition,
 draw by stalemate,
 draw by 50 move rule.

 victory by resignation,
 victory by checkmate
   '''
''' resign and draw are 200 by 200, the board itself is 640 by 640, settings and pause are 80 by 80'''


from turtle import *
import copy
import turtle
import time
import os
import threading

# run from the folder this file is in, so the .gif and .mp3 files are always found
os.chdir(os.path.dirname(os.path.abspath(__file__)))

try:
    from playsound import playsound as _playsound
except Exception:  # playsound missing or broken on this system: run without sound
    _playsound = None


def play_sound(file_name):
    '''plays a sound in the background so the board never freezes, and never crashes the game if sound fails'''
    if _playsound is None or not file_name:
        return

    def worker():
        try:
            _playsound(file_name)
        except Exception:
            pass

    threading.Thread(target=worker, daemon=True).start()


def flipped_view():
    '''true when the board is currently shown from team 1's side'''
    return options[17][1] and piece["turn"] == "1"


def screen_col(i):
    '''converts a board column index to the column it is drawn in on screen.
    the board list stores the files from h to a, so in the normal view the columns are mirrored
    to put the queen on d1 and a light square in the bottom right corner'''
    if 0 <= i <= 7 and not flipped_view():
        return 7 - i
    return i

options_str = '''
    show team numbers:

    dark mode: 

    highlight possible moves: 

    allow undo moves: 

    show material difference: 

    show info button: 

    allow en passant: 

    allow castling: 

    play sound effects: 

    highlight selected piece: 

    allow resignation: 

    allow mutual-agreement draw: 

    auto promote queen:

    show current team move:

    disable settings *PERMANENT*:

    allow pause:

    color king when game over:

    board flips:
    
'''

register_shape('info.gif')
register_shape('dark info.gif')
register_shape('dark info flip.gif')
register_shape('info flip.gif')

def chess(x,y):
    global piece, redo_undo, options, start_time, no_key_click
    start_time = time.perf_counter()
    '''the function that runs when the screen is clicked, is the main function and runs all the other functions and does calculations'''

    i = int((x+size_div_2)/num)#converts location on a piece["board"] to index number
    l = int(abs((y-size_div_2)/num))#converts location on a piece["board"] to line number

    if flipped_view():
        l = flip(l)
    if fit(0,i):
        i = screen_col(i)#converts the screen column back to the board column
    
    if piece["click counter post mate"] != 0:#checks if the game is over
        if piece["click counter post mate"] == 1:#if the game was onlly clicked once then draw the resatart and exit buttons
            restart_exit()
            piece["click counter post mate"] += 1
        elif 260 > x > -260 and 130 > y > -130: #checks if user clicked in the area of the restart and escape button
            if x > 0: 
                exit()#if the exit button is clicked exit
            else:
                starting_actions() #if the restart button is clicked rerun the starting actions
        return
    

    if piece["settings"]:#check if the settings buutton was just clicked
        if not(-260 < x < 260 and -430 < y < 430):#check if anywhere outside of the settings box was clicked
            reverse(40+(len(options)*19))#reverse the drawing
            piece["settings"] = False
            update()
            return
        for s,o in zip(range(len(options)),options):#iterate through all the buttons
            if 170 <= x <= 230 and 335-s*42 >= y >= 295-s*42: #checks if the button being iterated on was clicked
                if o[1]:#if the button was originally true but wasn ow clicked, turn it to false
                    options[s][1] = False
                    if options[s][0] == "team number":#if team number is turned off it means that highlight current move sjhould also be off
                        options[13][1] = False
                else:#if the button that was clicked was off turn it to true
                    options[s][1] = True
                    if options[s][0] == "show current move":#if show move is true turn on show team
                        options[0][1] = True
                break
        dark()#check to aply dark mode colors
        board_undo()#reset the board wtih the new settings
        settings()#rerun the settings
        bgcolor(piece["bg color"])#reset the backround color
        return
    

    if piece["promote"] != False:
        if between(piece["promote"][0],l,piece["promote"][0]+(3*piece["direction"])) and i == piece["promote"][1]:#checks if the user clicked one of the four options in the promotion area
            if l == 0 or l == 7:#if the user clicked on the queen turn the piece into a queen
                piece["board"][piece["current index"][0]][piece["current index"][1]] = f'q{piece["turn"]}'
            elif l == 1 or l == 6:#if the user clicked on the rook turn the piece into a rook
                piece["board"][piece["current index"][0]][piece["current index"][1]] = f'r{piece["turn"]}'
            elif l == 2 or l == 5:#if the user clicked on the horse turn the piece into a horse
                piece["board"][piece["current index"][0]][piece["current index"][1]] = f'h{piece["turn"]}'
            elif l == 3 or l == 4:#if the user clicked on the bishop turn the piece into a bishop
                piece["board"][piece["current index"][0]][piece["current index"][1]] = f'b{piece["turn"]}'

            l = piece["promote"][0]#change the indexes to the spot the pie e is promoting on
            i = piece["promote"][1]
            piece["possible move indexes"] = [[piece["promote"][0],piece["promote"][1]]]#add it to possible move indexes so the main fif statement runs
            piece["promote"] = False#since the promote happened can turn it to false now
            piece["promote happened"] = True#just so we know that the promotion just happened
            chess_board_drawn(piece["empty board"],piece["board"],True)#redraw the board

        else:
            return
        

    if piece["DRAW?"]:#if the draw button was clicked
        piece["DRAW?"] = False#make it false since it was already clicked
        if 520 > x > 420 and -270 < y < -170:#if the area of the green square was clicked acitvate a draw by mutual agreement
            tie("DRAW BY MUTUAL-AGREEMENT")
        else:#if the green square qwasnt clicked turn off the draw button
            reverse(54)
        return
    

    if piece["RESIGN?"]:#if resign button was clicked
        piece["RESIGN?"] = False#make it false since it was already clicked
        if -520 > x > -620 and -270 < y < -170:#if the area of the green square was clicked acitvate a victory by resignation
            win("VICTORY BY RESIGNATION")
        else:#if the green square qwasnt clicked turn off the resign button
            reverse(54)
        return
    

    if piece["info"]:#if info button was clicked
        piece["info"] = False
        board_undo()#if anywhere was clicked reset it so no ifs needed
        return
    

    if piece["pause"]:#if pause button was clicked
        if -200 < x < 200 and 150 > y > 50 or between(-610,x,-690) and between(350,y,430):#if the pause button itself was clicked or the 'resume' button was clicked 
            reverse(95)#rewverse the pause state
            piece["pause"] = False#turn off pause

        if -200 < x < 200 and 0 > y > -100:#if the 'exit' button was clicked exit the program
            exit()

        if -200 < x < 200 and -150 > y > -250:#if the restart button was clicked activate the starting actions
            starting_actions()
            piece["pause"] = False
        return
    

    for b in buttons:#makes all the buttons, iterates through a list built like so ['the cords of button', 'the function for the button', 'anything you want to enter into the function']
        if between(b[0],x,b[1]) and between(b[2],y,b[3]):#if the index clicked is withtin the index of the button
            if no_key_click:
                return
            no_key_click = True
            if len(b) > 5:#run the function with its arguments if it has any
                b[4](*b[5])
            else:
                b[4]()
            update()
            no_key_click = False
            return
        

    if not fit(l,i) or (piece["board"][l][i][1] != piece["turn"] and [l,i] not in piece["possible move indexes"]) or not(-320 < x < 320 and -320 < y < 320):
        '''checks if the index clicked is not on the board and that theres an actual piece of the opposite team where their clicking and fianlly checks if their clicking to see possible moves or moving a piece'''
    
        try:#if the user is clickeing off the baord or something unhighlight any higlighted pieces and reset all variables needed
            cover(piece["possible move indexes"]+[piece["current index"]])
            piece["possible move indexes"] = []
            piece["passant capture"] = []#resets the en passant list
            piece["passant target"] = []
            piece["king new location after castling"] = []#resets the castling list
            piece["switch highlight"] = False

        except:# goes here if they click off the board when nothing is highlighted, if so it should not cause error but jyst pass
            pass
        return
    

    if [l,i] in piece["possible move indexes"]:#activates if someone is clicking on somewhere that is a possible move
        if piece["promote happened"]:#if the promotion just happened no need to activate all the other stuff but just make it so a capture just happened and promote didnt jsut happne anymore
            piece["capture"] = True
            piece["moved pawn"] = True
            piece["promote happened"] = False
        else:
            redo_undo["backward"].append(copy.deepcopy(piece))#appends the current board to the undo list so that u can undo to that state whenever the user wants to
            piece["old board"] = copy.deepcopy(piece["board"])#gets a variable that is the board before the move is made
            redo_undo["forward"] = []#if a move was just made one cannot go forward anymore
            piece["switch highlight"] = False#nothing is being higholighted anymore
            piece["capture"] = True#a capture happened and if it didnt it will be turned off later
            piece["moved pawn"] = piece["board"][piece["current index"][0]][piece["current index"][1]][0] == "p"#remember if a pawn moved, for the 50 and 75 move rules

            if piece["passant target"] != [] and [l,i] == piece["passant target"]:#if there is a index in the passant capure lsit, and if that index is being clicked means en passant is happening
                '''checks if the list which has the en passant moves isnt empty meaning en passant is possible and checks if  the move isnt moving forward but rather going for the en passant', and then deletes the pawn on the en passant index since it was captured'''
                piece["captured"] = piece["board"][piece["passant capture"][0]][piece["passant capture"][1]]
                piece["board"][piece["passant capture"][0]][piece["passant capture"][1]] = "  "#the piece being en passanted gets captured

            elif piece["board"][l][i] == "  ":# if the piece is being moved to an empty square a capture didnt happen
                piece["capture"] = False
            else:
                piece["captured"] = piece['board'][l][i]

            if [l,i] in piece["king new location after castling"]:#sees if player is trying to castle by seeing if the castle index is the same as the index of what the player clicked
                direction = int((3-i)/abs(3-i))#edetermines what direction the castle is being done, +1 for left and -1 for right
                rook_column = 0 if direction == 1 else 7#based on direction determine what side of the boatd we are on
                move(l,rook_column,l,3-direction)#move the king to its new location
                piece["sound"] = "castle.mp3"#apply the castling sound

            elif (l == 0 or l == 7) and piece["board"][piece["current index"][0]][piece["current index"][1]][0] == "p": #if a pawn reaches one of the two ends of the board
                '''checks if a pawn has reached one of the ends of the board and since pawns cant move backwards it promotes it to a queen'''
                piece["sound"] = "promote.mp3"

                if options[12][1]:#if auto queen is true automatically make the promotiion a queen
                    piece["board"][piece["current index"][0]][piece["current index"][1]] = piece["board"][piece["current index"][0]][piece["current index"][1]] .replace("p","q")#makes the pawn a queen

                else:#if auto promote isnt on
                    piece["promote"] = [l,i]#get the indexes of where we are promoting to
                    cover(piece["possible move indexes"]+[piece["current index"]])#cover the highlight of where the piece can go and the highligh of the piece
                    [(box(x[0],x[1],piece["board color"][0],3.801) if (x[0]+x[1]) % 2 == 0 else box(x[0],x[1],piece["board color"][1],3.801)) for x in [piece["current index"]]]#cover the current piece index 
                    promote(l,i)#activate the promote function 
                    return
                
            elif piece["capture"]:
                piece["sound"] = "capture.mp3"#if capture is true activate the capture sound

            else:
                piece["sound"] = "move-self.mp3"#if no capture happened then just have the move sound play

        move(piece["current index"][0],piece["current index"][1], l,i)#moves the piece to its new location which was determine
        if not(options[17][1]):
            chess_board_drawn(piece["old board"],piece["board"])#draws out the new board after the moves are done
            update()
            move_time = time.perf_counter() - start_time
            if move_time > 0.03:
                board_undo()

        piece["possible move indexes"] = []

        if check():#checks if the king is currently in check

            for x in indexes:#iterates through all indexes of the baord
                if piece["board"][x[0]][x[1]][1] == piece["king in check"] and highlight(x[0],x[1],True) != []:#if the team of the piece being iterated on is the same team as the king in checks team, and if there is a possible move that move can do to block check 
                    '''checks if the current piece has a possible move which would result in the king not being in check'''
                    piece["sound"] = "move-check.mp3"#make the sound be the check sound, and jsut return nsince the game should still be ongoing
                    break

            else:#activates if there are no ways to block check, meaning its checkmate since the blocker check never had a break
                win("VICTORY BY CHECKMATE")#make the victory by checkmate
                return
            
        else:#if it isnt check

            for x in indexes:#this is what chekcs for stalemate
                if piece["board"][x[0]][x[1]][1] != piece["turn"] and highlight(x[0],x[1],True) != []:#if the piece being iterated on is on theopposing team and if that piece can make a move
                    break

            else:#if no moves can be made its a draw by stalemate
                tie("DRAW BY STALEMATE")
                return
            
        if not piece["moved pawn"] and piece["capture"] == False:#checks if a pawn moved or not, and if a piece has been captured or not to add to counter that checks for 50 and 75 move rules
            piece["counter"] += 1
            
        else: #reset the counter if the board progressed and reset repetition since there is no way to achieve that same board again
            piece["counter"] = 0
            piece["repitition"] = {}

        if piece["counter"] >= 150:#counter counts each player's move, so 75 full moves is 150
            tie("DRAW BY 75 MOVE RULE")
            return
        
        if draw_insufficient():#if the draw by insufficient material checker turns true then activate a tie by insufficient material
            tie("DRAW BY INSUFFICIENT MATERIAL")
            return
        
        check_castle()#check and apply any changes made in moves for any of the four rook or two kings which would make it so they cannot castle in the future

        piece["turn"] = "2" if piece["turn"] == "1" else "1"#switches the turn count to the next players turn since the move was made
        piece["direction"] = -1 if piece["turn"] == "1" else 1#switches the direction the next players since the move was made

        team_side()#draw the team sides titltles

        if options[17][1]:
            board_undo()
        update()




        ''' code for threefold repitioitnh, it first checks if the positiion aoready happened and if it did it ads one to the amount of times then it checks if it already happened three ties if so it makesa draw and if it hasnt happend yet it just adds it o the dictionary'''
        position = position_key()
        piece["repitition"][position] = piece["repitition"].get(position, 0) + 1#add one to the count of the current position
        if piece["repitition"][position] == 3:#if the position has happened three times activate a draw by repitition
            tie("DRAW BY THREEFOLD REPITITION")
            return

        if options[8][1]:#play the sound which was decided tgo be played
            play_sound(piece["sound"])  


    elif piece["board"][l][i][1] == piece["turn"]:#checks if the piece being clicked on is on the team of the curent plalyers turn 
        '''goes to this elif if the user isjust clicking on a piece to see where it could go and activates if the its the correct players turn'''
        turn(l,i)#activate the turn function
        update()
        highlight_time = time.perf_counter() - start_time

        if highlight_time > 0.03:
            board_undo()


    else: #if its not the selected pieces teams turn to move omit the click and return the function
        return


def position_key():
    '''a position only repeats if the board, the team to move and the castling rights are all the same'''
    return str(piece["board"]) + piece["turn"] + str(piece["can castle"])


def write_post(string):
    "writes a strign down with a box with a balck outline which covers the whole word"

    goto(-12*(len(string))+8, 441)
    filbox(24*len(string)-16,57,piece["game over title"][0],True)
    color(piece["game over title"][1])
    goto(0,393)
    write(string,align="center", font=("courier",35,"bold"))#draws the arrow icon
    update()

    if options[8][1]:
        play_sound("game-end.mp3")


def filbox(wide,length,co,outline = False,width_outline = 4):
    '''makes a rectangle or bodx based on parpameters put in and fills it with a color'''

    if outline:#if the program wnats an ouitline
        down()#put the pendown
        width(width_outline)#make the width the desired width
        color("black")#change the outline color to black
        
    setheading(0)
    begin_fill()#begin filling

    for i in ([wide,length,wide,length]):#iterate through the four sides
        forward(i)#go forward the side
        right(90)#turn 90 degrees

    color(co)#chagne the fill color to the users desired color
    end_fill()#end fill 

    if outline:#if the outline was made get the pen up
        up()


def fit(l,i):
    '''checks if the index would fit on the board'''
    return 7 >= l >= 0 and 7 >= i >= 0


def flip(num):
    if fit(num,num) and options[17][1] and piece["turn"] == "1":
        return -1*(num-7)
    return num


def go_flip(num1,num2,num3,num4):
    if flipped_view():
        goto(num1,num2)
    else:
        goto(num3,num4)


def box(l,i,col,size = 3.8,struc = "square", draw_icon = False,use_cords = False,draw_dif_piece = False):
        '''draws a tile on the board based on the index and line and col and shape and size put into the function'''
        color(col)#changes color to the color entered into function
        if not use_cords:#wants to use line and index
            goto(((screen_col(i)-4)*num)+num_div_2,(((flip(l)-4)*-num)-num_div_2))#goes to the location where the index would be
        else:
            goto(l,i)
        if turtlesize() != size:
            turtlesize(size)##chagnes size to tize entered into the function
        shape(struc)#draws the shape
        stamp()#stanmps down the shape

            
        if (struc == "square" and size == 3.8) or draw_icon:#checks if current thing being drawn is a tile, and if it is goes to draw piece

            if draw_dif_piece != False:
                current_piece = draw_dif_piece
            else:
                current_piece = piece["board"][l][i]

            piece_icon = pieces_icon[current_piece]

            goto(((screen_col(i)-4)*num)+num_div_2+1,((flip(l)-4)*-num)-num)#goes to the location where the piece needs to be drawin

            color(piece_icon[0])#changes color to the current team color
            write(piece_icon[1],align="center", font=("",num))#draws the piece icon

def team_side(draw_anyway = False):
    '''draws the team side titles, and also highlights the team side which has the current move'''

    if options[0][1] or draw_anyway:#if show team numbers is true 

        go_flip(-313,360,40,-321)#goes to needed spot for team one

        if not(options[13][1]) or piece["turn"] == "1":#changes the color based on wether or nots its the teams turn
            filbox(275,40,piece["team bar color"][0],True)
        else:
            filbox(275,40,piece["team bar color"][1],True)

        go_flip(-176,323,178,-357)

        color("black")
        write("TEAM 1 SIDE",align="center", font=("courier",30,"bold"))#writes the team one side

        go_flip(40,-321,-313,360)

        if not(options[13][1]) or piece["turn"] == "2":#changes the color based on wether or nots its the teams turn
            filbox(275,40,piece["team bar color"][0],True)
        else:
            filbox(275,40,piece["team bar color"][1],True)
        
        go_flip(178,-357,-176,323)

        color("black")
        write("TEAM 2 SIDE",align="center", font=("courier",30,"bold"))


def four_boxes(draw_anyway = False):
    '''DRAWING THE FOUR BOXES ON EACH SIDE OF THE CHESS BOARD''' 

    if options[4][1] or draw_anyway:#if show material differnece is true
        box(-0.86,3.5,"black",3)#drawing the box on the bottom of the chess board
        box(7.86,3.5,"black",3)#drawing the box on the top of the chess boardf

    if options[3][1] or draw_anyway:#if undo moves is true
        box(3.5,-0.9,"black",3)#drawing the box on the left of the chess board
        box(3.5,7.9,"black",3)#drawing the box on the right of the chess board
        color(piece["arrow color"])#change color to arrow color
        goto(-350,-25)
        write("←",align="center", font=("",45))#draws the arrow icon on the left of the scree
        goto(350, -25)
        write("→",align="center", font=("",45))#draws the arrow icon on the right of the screen

def chess_board_drawn(list1,list2, reverser = False,draw_pieces = True):
    '''the function that draws the chess board'''

    for x in indexes:#goes through all the indexes
        if list2[x[0]][x[1]] != list1[x[0]][x[1]] or [x[0],x[1]] in piece["possible move indexes"]:#check if index needs to be drawn
            if (x[0]+x[1]) % 2 == 0:
                box(x[0],x[1],piece["board color"][0],3.8,"square",False,False,False)
            else:
                box(x[0],x[1],piece["board color"][1],3.8,"square",False,False,False)# draws the piece and calculates alternating color for piece["board"]

    piece["captured list"][piece["captured"][1]].append(piece["captured"])
    piece["captured"] = "  "

    ''' drawing the number of material differne3ce between the teams in their respective boxes'''
    if ((piece["capture"] or reverser) or options[17][1]) and options[4][1]:

        '''caclulates the sum of each teams material'''

        piece["two total"] = sum([sum([int(i.replace("2","").replace("p","1").replace("b","3").replace("h","3").replace("r","5").replace("q","9").replace("k","0")) for i in i1 if i[1] == "2"]) for i1 in piece["board"]])
        piece["one total"] = sum([sum([int(i.replace("1","").replace("p","1").replace("b","3").replace("h","3").replace("r","5").replace("q","9").replace("k","0")) for i in i1 if i[1] == "1"]) for i1 in piece["board"]])

        box(-0.86,3.5,piece["differencial color"][0],2.6)#drawing the box on the bottom of the chess pboard
        box(7.86,3.5,piece["differencial color"][0],2.6)#drawing the box on the top of the chess board
        color(piece["differencial color"][1])

        go_flip(0,-365,0,332)

        write(f'+{piece["one total"]-piece["two total"]}'.replace("+-","-"),align="center", font=("courier",30,"bold"))#writes the material differece

        go_flip(0,332,0,-365)

        write(f"+{piece['two total']-piece['one total']}".replace("+-","-"),align="center", font=("courier",30,"bold"))#writes the material differece

        goto(0,0)
        if draw_pieces:
            team_list = ["2","1"]
            if options[17][1] and piece["turn"] == "1":
                team_list = ["1","2"]

            goto(-35,-365)
            filbox(len(piece["captured list"][team_list[1]])*-22-10,-40,piece["bg color"])

            goto(35,325)
            filbox(-len(piece["captured list"][team_list[0]])*-22+10,-40,piece["bg color"])

            icon_tracker()

def icon_tracker():
        for p,iter in zip(sorted(piece["captured list"]["1"], key = lambda i : i.replace("p","1").replace("b","4").replace("h","3").replace("r","5").replace("q","9").replace("k","0")),range(len(piece["captured list"]["1"]))):
            piece_icon = pieces_icon[p]
            go_flip(50+iter*22,320,-45-iter*22,-360)
            color(piece_icon[0])
            write(piece_icon[1],align="center", font=("courier",40,"bold"))

        for p,iter in zip(sorted(piece["captured list"]["2"], key = lambda i : i.replace("p","1").replace("b","4").replace("h","3").replace("r","5").replace("q","9").replace("k","0")),range(len(piece["captured list"]["2"]))):
            piece_icon = pieces_icon[p]
            go_flip(-45-iter*22,-360,50+iter*22,320)
            color(piece_icon[0])
            write(piece_icon[1],align="center", font=("courier",40,"bold"))


def resign_draw_info(draw_anyway = False):
    '''draws all the isolated buttons like the info,pause,resign,draw,settings'''

    '''draw the resign button'''
    if options[10][1] or draw_anyway:
        box(3.5,-3,"black",10)#outline of button
        box(3.5,-3,piece["resign draw info color"][0],9)#color of button
        goto(-519, -137.5)
        color("black")
        write("×",align="center", font=("courier",250))#icon of button

    '''draw the draw button'''
    if options[11][1] or draw_anyway:
        box(3.5,10,"black",10)#outline of button
        box(3.5,10,piece["resign draw info color"][1],9)#color of button
        goto(521, -165)
        color("black")
        write("=",align="center", font=("courier",300))#icon of button

    '''draw info button'''
    if options[5][1] or draw_anyway:
        box(8.6, 3.5,piece["resign draw info color"][2],2)#color of button
        goto(1,-425)
        color(piece["resign draw info color"][3])
        write("i",align="center", font=("courier",30))#icon of button

    '''draw the settings button'''
    if options[14][1] == False or draw_anyway:
        box(650,390,"black",4,"square",False,True)#outline of button
        box(650,390,"grey",3.5,"square",False,True)#color of button
        color("black")
        goto(651,334)
        write("⚙",align="center", font=("courier",100))#icon of button
        color("grey")
        turtlesize(1)
        goto(650,390)
        shape("circle")
        stamp()

    '''draw the pause button'''
    if options[15][1] or draw_anyway:
        box(-650,390,"black",4,"square",False,True)#outline of button
        box(-650,390,piece["pause color"][0],3.5,"square",False,True)#color of button
        color("black")
        goto(-649,332)
        write("⏸",align="center", font=("courier",100))#icon of button


def pause():
    '''the function that draws the pause button'''
    if options[15][1]:#if allow pause is true
        goto(-240,300)
        filbox(480,600,piece["pause color"][0],True,15)#draws the box of the pause menu

        goto(-240,300)
        filbox(480,100,piece["pause color"][0],True,15)#draws the box for the title 'game puased'
        goto(0,218)
        color("black")
        write("GAME PAUSED",align="center", font=("courier",60,"bold"))#writes game paused within the box
    
        for x in range(3):#draws the boxes for the three options in the pause menu
            goto(-200,150-(x*150))
            filbox(400,100,piece["pause color"][1],True,10)

        color("black")
        goto(0,50)
        write("RESUME",align="center", font=("courier",90))#writes resume in its corresponding box

        goto(0,-100)
        write("QUIT",align="center", font=("courier",90))#writes quit in its corresponding box

        goto(0,-250)
        write("RESTART",align="center", font=("courier",90))#writes restart in its corresponding box

        piece["pause"] = True

def refresh_screen():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["settings"] == piece["info"] == piece["click counter post mate"] == piece["promote"] == piece["pause"] == no_key_click:
        print("*screen refreshed*")
        no_key_click = True
        board_undo()
    update()
    no_key_click = False

def esc_pause():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["settings"] == piece["info"] == piece["click counter post mate"] == piece["promote"] == no_key_click:
        no_key_click = True
        if piece["pause"]:
            reverse(95)
            piece["pause"] = False
        else:
            pause()
    update()
    no_key_click = False

def setting_open():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["pause"] == piece["info"] == piece["click counter post mate"] == piece["promote"] == no_key_click:
        no_key_click = True
        if piece["settings"]:
            reverse(40+(len(options)*19))#reverse the drawing
            piece["settings"] = False
        else:
            settings()
    update()
    no_key_click = False

def forward_arrow():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["settings"] == piece["info"] == piece["click counter post mate"] == piece["pause"] == piece["promote"] == no_key_click:
        no_key_click = True
        forward_backward("forward","backward")
    update()
    no_key_click = False

def backward_arrow():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["settings"] == piece["info"] == piece["click counter post mate"] == piece["pause"] == piece["promote"] == no_key_click:
        no_key_click = True
        forward_backward("backward","forward")
    update()
    no_key_click = False

def i_info():
    global no_key_click
    if False == piece["RESIGN?"] == piece["DRAW?"] == piece["settings"]  == piece["click counter post mate"] == piece["pause"] == piece["promote"] == no_key_click:
        no_key_click = True
        if piece["info"]:
            piece["info"] = False
            board_undo()
        else:
            info()
    update()
    no_key_click = False


def settings():
    if options[14][1] and piece["settings"] == False:
        return

    register_shape("on.gif")
    register_shape("off.gif")

    goto(-250,430)
    filbox(500,95+42*len(options),piece["setting color"][0],True,20)
    goto(-250,430)
    filbox(500,95,piece["setting color"][0],True)

    goto(0,338)
    color(piece["setting color"][1])
    write("SETTINGS",align="center", font=("courier",80))
    for x in range(len(options)):
        goto(-250,335-x*42)
        filbox(500,42,piece["setting color"][0],True)

    goto(-65,-284-((len(options)-14)*42))
    color(piece["setting color"][1])
    write(options_str,align="center", font=("courier",20,"bold"))

    for x,o in zip(range(len(options)),options):
        goto(200,312-42*x)
        if o[1]:
            shape("on.gif")
        else:
            shape("off.gif")
        stamp()
    piece["settings"] = True


def info():
    if not(options[5][1]):
        return
    if options[1][1]:
        if options[17][1] and piece["turn"] == "1":
            shape('dark info flip.gif')
        else:
            shape('dark info.gif')
    else:
        if options[17][1] and piece["turn"] == "1":
            shape('info flip.gif')
        else:
            shape("info.gif")
    goto(-4.9,4)
    stamp()
    board_undo(False)
    update()
    piece["info"] = True


def resign_or_draw(which, adder):
    if which == "DRAW?" and not(options[11][1]) or which == "RESIGN?" and not(options[10][1]):
        return
    if piece["counter"] >= 100 and which == "DRAW?":#counter counts each player's move, so 50 full moves is 100#cheks if someone wants a draw when fifty moves have not made any progress, not an instant draw since player has to call the draw
        tie("DRAW BY 50 MOVE RULE")
        return

    else:
        goto(-670+(adder*1040),-70)
        filbox(300,100,piece["confirm"][0],True,10)

        goto(-515+(adder*1040),-155)
        color(piece["confirm"][1])
        write(which,align="center", font=("courier",65,"bold"))

        goto(-620+(adder*1040),-170)
        filbox(100,100,"green",True,10)
        goto(-520+(adder*1040),-170)
        filbox(100,100,"red",True,10)

        piece[which] = True


def king_color(color1,color2):
    if options[16][1]:
        for x in indexes:
            if piece["board"][x[0]][x[1]] == f"k{piece['king in dangers team number']}":
                box(x[0],x[1],"black",3.3)#highlights the losing index on the screen
                box(x[0],x[1],color1,2.8,"square",True)

            elif piece["board"][x[0]][x[1]][0] == "k": #makes the winnnig kings color 
                box(x[0],x[1],"black",3.3)#highlights the losing index on the screen
                box(x[0],x[1],color2,2.8,"square",True)


def post_game_screen():
    piece["click counter post mate"] += 1

    if piece['king in dangers team number'] == "1":
        win_list = ["gold","🏆","dark red","❌"]
    elif piece['king in dangers team number'] == "2":
        win_list = ["dark red","❌","gold","🏆"]
    else:
        win_list = ["grey","=","grey","="]

    if options[17][1] and piece["turn"] == "1":
        top = -0.86
        bottom = 7.86
    else:
        top = 7.86
        bottom = -0.86

    box(bottom,3.5,"black",3)#drawing the box on the bottom of the chess board
    box(top,3.5,"black",3)#drawing the box on the top of the chess board
    box(bottom,3.5,win_list[2],2.6)#drawing the box on the top of the chess board
    box(top,3.5,win_list[0],2.6)#drawing the box on the top of the chess board

    color("black")
    go_flip(1,323,1,-375)
    write(win_list[1],align="center", font=("courier",43))#draws the arrow icon

    color("black")
    go_flip(1,-375,1,323)
    write(win_list[3],align="center", font=("courier",43))


def move(l,i,l2,i2,switch = "  "):
    '''accepts two locations on the board and is the function that changes the variables when you move a piece'''
    piece["board"][l2][i2], piece["board"][l][i] = piece["board"][l][i], f"{switch}"


def forward_backward(forward_or_backward,other):
    if options[3][1]:
        '''the function thst makes makes the variables chnge when the board is borught forward or backward with the undk buttons'''
    
        if redo_undo[forward_or_backward] == []:
            return
        '''decides wether to go back one move or forward one move'''
        redo_undo[other].append(copy.deepcopy(piece))

        if piece["switch highlight"]: 
            cover(piece["possible move indexes"]+[piece["current index"]])
    

        for key in piece:
            piece[key] = redo_undo[forward_or_backward][-1][key]


        redo_undo[forward_or_backward].pop()#remove it since its the new baord
        piece["possible move indexes"] = []
        piece["current index"] = []
        piece["switch highlight"] = False
        dark()#keep the current color settings after going back or forward
        board_undo()


def tie(how_draw):
    piece['king in dangers team number'] = 0
    board_undo()
    post_game_screen()
    king_color("gray40","gray40")
    write_post(how_draw)


def win(how_win):
    if how_win == "VICTORY BY CHECKMATE":
        piece['king in dangers team number'] = piece["opposite team"][piece["turn"]]
    else:
        piece['king in dangers team number'] = piece["turn"]
    board_undo()
    post_game_screen()
    king_color("red","gold")
    winner = piece["opposite team"][piece['king in dangers team number']]#the king in danger is the loser, so the other team won
    write_post(f"TEAM {winner} {how_win}")


def draw_insufficient():
        '''the follwiing lines is the code that checks and activates a draw by insufficient materials, the rules are accoedinfg to the chess.com website and may differ from rules like the FIDE rules'''
        others = []#every piece except the kings, saved as [type, square color]
        for x in indexes:
            p = piece["board"][x[0]][x[1]]
            if p != "  " and p[0] != "k":
                others.append([p[0], (x[0]+x[1]) % 2])

        if others == []:#king against king
            return True
        if len(others) == 1 and others[0][0] in ["b","h"]:#king and one bishop or one knight against a king
            return True
        if all(o[0] == "b" for o in others) and len(set(o[1] for o in others)) == 1:#only bishops left and all on the same square color
            return True
        return False


def board_undo(clearer = True):
    if clearer:
        clear()
    box(3.5,3.5,"black",32.2,"square")#draws the outline of the piece["board"], just a large black square box covering the screen
    four_boxes()
    team_side()
    chess_board_drawn(piece["empty board"],piece["board"],True,clearer)#creates an a list of list that is equal to the tiles which are on the chess piece["board"], each row is its own list, and each tile equals ""
    resign_draw_info()
    if piece["switch highlight"]:
        turn(piece["current index"][0],piece["current index"][1])


def promote(l,i):
    for d,what_piece in zip(range(4),["q","r","h","b"]):
        box(l+piece["direction"]*d,i,"black",4.2)
        box(l+piece["direction"]*d,i,piece["promote color"],3.81,"square",True,False,f'{what_piece}{piece["turn"]}')


def between(num1,num2,num3):
    if num1 >= num2 >= num3:
        return True
    if num1 <= num2 <= num3:
        return True
    return False


def restart_exit():
    goto(-260,130)
    filbox(260,260,"green",True,15)
    goto(0,130)
    filbox(260,260,"red",True,15)
    goto(-120,-155)#goes to the location where the piece needs to be drawin
    color("black")
    write("⟳",align="center", font=("",330))#draws the piece icon
    goto(135,-150)#goes to the location where the piece needs to be drawin
    write("×",align="center", font=("",300))#draws the piece icon


def reverse(num):
    for u in range(num):
        undo()


def check_castle():
    for row_number,team_number in zip([0,7],[1,2]):#iterates through both row numbers where the kings are originally
        for rook_column_number in [0,7]:#iterates through column numbers where rooks first start
            if piece["board"][row_number][rook_column_number] != f"r{team_number}" or piece["board"][row_number][3][0] != "k":
                '''activates if the piece on the kings starting square is no longer a king, meaning the king was moved, meanign castling on that row is no longer possible, or also activates if the rook on that row and index was moved also meanigng you cant castle on that side''' 
                piece["can castle"][row_number][rook_column_number] = False#since the king moved make the rows 'can castle' variable both false


def turn(l,i):
    piece["passant capture"] = []#resets the en passant list
    piece["passant target"] = []
    piece["king new location after castling"] = []#resets the castling list
    if piece["switch highlight"]: 
        cover(piece["possible move indexes"]+[piece["current index"]])
        '''visually resets all of the possible moves which were highlighted on the piece["board"] (basically unhiglighting it) and unhighlightd the previously selected piece'''
    if options[9][1]:
        box(l,i,piece["highlight color"])#highlights the current index on the screen
    piece["possible move indexes"] = highlight(l,i,True)#gets a list of all the possible move indexes
    piece["current index"] = [l,i]#gets a list of the current index
    piece["switch highlight"] = True
    if options[2][1]:
        pos_move_highlight(piece["possible move indexes"])


def pos_move_highlight(list):
    for x in list:
        box(x[0],x[1],piece["move highlight color"][0],1,"circle")
        box(x[0],x[1],piece["move highlight color"][1],0.7,"circle")


def check(team = 0):
    '''function that returns true if the king is currently in check, and flse if he isnt'''

    for i in indexes:#iterates throgu hall the indexes
        index = i[0]
        line = i[1]

        if piece["board"][index][line][0] == "k" and (team == 0 or piece["board"][index][line][1] == team):
            '''checks if current index has a king on it, and checks if the function is only supposed to check for checks on a certain teams king rather than both kings'''

            for type_of_piece in ["p","k","h","q","r","b"]:#iterates through a list of all possible pieces
                if highlight(index,line,False,type_of_piece) == "king in check":

                    '''checks for check by checking if a switch to the king is made with any of the five piece, would the piece which was switched with the king threaten a piece which is the same as itself but on the other team. and if that is the case that means that that piece found is threatening the square the king is on, so the function returns king is in check'''

                    piece["king in check"] = piece["board"][index][line][1]#asssign the kings team number to a variable
                    return True
    return False


def cover(ilist): 
    for x in ilist:
        if (x[0]+x[1]) % 2 == 0:
            box(x[0],x[1],piece["board color"][0])  
        else:
            box(x[0],x[1],piece["board color"][1])


def highlight(l,i,prevent_illegal = False,scenario_check_checker = False):
    '''function that returns a list of all possible moves the piece located on the line and index sent into the function can make'''

    legal_moves = []#list for all possible moves excluding illegal moves
    possible_moves = []#list for all possible moves including illegal moves
    passant_moves = {}#en passant target square -> square of the pawn it captures
    piece_type = piece["board"][l][i][0]#get a variable for the type of the piece currently selected

    if scenario_check_checker != False:
        '''makes the scenario to help check for checks where if a piece was one of the six would a piece of the same type but on another team threaten it'''
        piece_type = scenario_check_checker#chagne the piece type to be that of the current scenario neededto check for checks




    if piece_type == "p":#checks if the piece is a pawn

        for x in [[2,6,-1,3],[1,1,1,4]]:#iterates through a list which is made like so [team number, the line number in which that teams pawns start, does the team pawns of that team move forward or backward meaning either +1 or -1 on the indexes]
            if int(piece["board"][l][i][1]) == x[0]:
                '''checks if the team number of the x variables team is the same as that of the selected pawn on the piece["board"], turns the piece["board"] number into int sine its a stirng originally'''

                if fit(l+x[2],i) and piece["board"][l+x[2]][i][0] == " ": #checks if the space infront of the pawn is empty and on not outside of the board
                    possible_moves.append([l+x[2],i])#if the previous conditions apply add the index to the lsit of possible moves

                    if l == x[1] and piece["board"][l+(x[2]*2)][i][0] == " ": 
                        '''checks if the pawn is on its starting row, and if it that means the pawn is capable of moving two tiles forward so it checks if the spot two tiles forward is empty'''
                        possible_moves.append([l+(x[2]*2),i])#appends the possible move indexes to the possible move list

                for side in [1,-1]:#iterates through two sides, this checks both sides of the pawn for potential en passants and diagonal captures
                    if fit(l+x[2],i+side): #checks if the the index one tile diagonal (left or right depending on side being iterated on) is a index on the board
                        if piece["board"][l+x[2]][i+side][1] == str(x[0]+x[2]): # checks if the tile diagonal to the pawn has a piece on it to make the diagonal capture possible
                            possible_moves.append([l+x[2],i+side])#appends the possible move indexes to the possible move list
                        '''en passant'''
                        if options[6][1] and l == x[3]:
                            if fit(l,i+side) and piece["board"][l][i+side][0] == "p" and piece["board"][l+x[2]][i+side] == "  " and piece["board"][l][i+side] != piece["board"][l][i]:

                                '''checks if the piece one tile horizontal (left or right dependign on iterated side) fits on the board, and also checks if that tile has a pawn of the opposite team on it to make en passant possible'''
                                if piece["old board"][l+(x[2]*2)][i+side][0] == "p" and piece["board"][l+(x[2]*2)][i+side] == "  " and piece["old board"][l][i+side] == "  " and piece["old board"][l+x[2]][i+side] == "  ":
                                    '''checks if the pawn which just appeared next to our pawn was moved two tiles forward last move by checking if it was there in the older version of the piece["board"]. also checks that that piece that was a pawn in the older version is not there anymore, indicating it was just moved which verifies the fact that en passant is possible'''
                                    possible_moves.append([l+x[2],i+side])#appends the possible move indexes of the en passant to the possible move list
                                    passant_moves[(l+x[2],i+side)] = [l,i+side]
                                    if scenario_check_checker == False:#only a real selected pawn sets up en passant, not the check checker
                                        piece["passant capture"] = [l,i+side]#assigns the index of the pawn that can be caputred through en passant to its variable
                                        piece["passant target"] = [l+x[2],i+side]#the square the pawn lands on


    elif piece_type == "h" or piece_type == "k":#activates if the current piece is either a king or a horse
        for move_index in piece[piece_type]: 
            '''iterates through a list of indexs which repeesent how much u would need to add or subtract
            from the current index to do a possible move for the corresponding piece (king or horse)
            *since both pieces have a set amount of moves you can do around themselves*'''

            if fit(move_index[0]+l,move_index[1]+i) and piece["board"][l][i][1] != piece["board"][l+move_index[0]][i+move_index[1]][1]:
                '''checks if the index plus the numbers you would need for it to be a possible move fit on the piece["board"]. also makes sure that their isnt a piece which is on the same team as itself on that index'''
                possible_moves.append([l+move_index[0],i+move_index[1]])#appends the possible move indexes to the possible move list


    if piece_type == "k" and scenario_check_checker == False and options[7][1]:#activates if the function isnt being run by the check checker and if the piece is a king

        for row_number in [0,7]:#iterates through both backranks indexs 
            if row_number != l or i != 3:#a king can only castle on its own back rank from its starting square
                continue
            for rook_column,king_new_index,direction in zip([0,7],[1,5],[1,-1]):
                '''gets three variables first the rook column which just means what index the rook is on, king new index is just where the kings index can be after castling, and direction is the side in which the king will be moving differenciated by 1 and -1'''

                if "".join(piece["board"][row_number][piece["castling indice"][rook_column][0]:piece["castling indice"][rook_column][1]]).replace(" ","") == "" and piece["can castle"][row_number][rook_column]:
                    '''checks if the indexes between the rook and the king are empty have no pieces on them to make castling possible, also checks if that rook or king has been moved or not. gets the indice list from a preexisting list in the dictionairy "piece" when the row column of the rook is plugged in it gives you a list of the relevant indices'''
                    piece["board"][row_number][3-direction] = piece["board"][l][i]
                    '''make the position on the piece["board"] which is in the castling path a king so you can check if theres a check on the path since if there was check on said path that would mean castling would not be possible'''

                    if not check(piece["board"][l][i][1]): 
                        '''check if theres check on any kings which are on the team number which i put through the function, more specifaclly checking for the king just in castling path'''
                        possible_moves.append([l,king_new_index])#appends the possible castling indexes to the possible move list
                        piece["king new location after castling"].append([row_number,king_new_index])# assign the indexes of where the king would be if it castled to the variable and also add the directon in which the kings index is moved.

                    piece["board"][row_number][3-direction] = "  "#revert the change made for checking if the castling path has checks




    if piece_type == "r" or piece_type == "q" or piece_type == "b": #activates if the piece is a rook a queen or a bishop

        for r_or_b in range(2): #iterates through two numbers which dictate wither the rook moves are getting calculated or the bishop moves are getting calculated
            for direction in range(4):#iterates through the rook or bishop four differnet directions the pieces can move in
                for x,y in zip(range(-1,-8,-1),range(1,8)):# gets two iterators which represent both the cardinal lines which you could have on a piece["board"]

                    r_or_b_list = [[[x+l,i],[y+l,i],[l,y+i],[l,x+i]][direction],[[x+l,y+i],[x+l,x+i],[y+l,y+i],[y+l,x+i]][direction]][r_or_b]
                    '''this many imbedded lists, firstly there are four lists each calcualting what the indexes would be for each direction, the direction iterator is what desice which one is being calculated currently, there are two of these lists one for the moves of a bishop and one for the moves of a rook, wether rook moves or bishop moves are being calculated is decided by the r_or_b iterator'''
                    
                    if not fit(r_or_b_list[0],r_or_b_list[1]) or piece["board"][r_or_b_list[0]][r_or_b_list[1]][1] == piece["board"][l][i][1]:
                        '''checks if the current direction that is being calculated in the r or b list is either going outside of the piece["board"] or hitting another piece of the same team, and if so it breaks out of the loop to move on to the next direction'''
                        break

                    if piece_type == "r" and r_or_b == 0 or piece_type == "q" or piece_type == "b" and r_or_b == 1:
                        '''since the rook moves only get calculated when the r or b equals zero it appends the r or b list when the piece tupe is rook only when r or b equals 0 and the same thing for bishops when r or b equals 1, when it comes to queen it just appends the rook calculations and the bishop calculations regardless of r or b since the queen is just the rook plus the bishop'''
                        possible_moves.append(r_or_b_list)#appends the possible move indexes to the possible move list

                    if piece["board"][r_or_b_list[0]][r_or_b_list[1]] != "  ":
                        '''this stops the calculation for a direction if the piece is an enemy piece, sine you need the enemy pieces index to be included in the possible moves its places after the possible moves are appended'''
                        break







    if prevent_illegal:#if the final list shoudnt have the moves which would cause check or enter check or along those lines

        for x in possible_moves:#iterate thorugh the possible moves which have already been clacua;lted
            old = piece["board"][x[0]][x[1]]#save the current variable for future use
            team = piece["board"][l][i][1]
            captured_square = passant_moves.get((x[0],x[1]))
            if captured_square:#en passant also removes the captured pawn, which can uncover a check
                captured_pawn = piece["board"][captured_square[0]][captured_square[1]]
                piece["board"][captured_square[0]][captured_square[1]] = "  "
            move(l,i,x[0],x[1])#move the current piece sleected to othe current possible move beign iterated though

            if not check(team):
                '''check if the move that just occured would cause the king of the team that mad ethe move to suddenly be in check, if not activate if statement'''
                legal_moves.append(x)# since this move wont cause check append it to the list of legal moves

            move(x[0],x[1],l,i,old)#reverse the move to its original state since check haas already been checked for
            if captured_square:
                piece["board"][captured_square[0]][captured_square[1]] = captured_pawn




    if scenario_check_checker != False:
        for x in possible_moves:#iterates through all possible moves the hypothetical pice can make
            if piece["board"][x[0]][x[1]][1] != piece["board"][l][i][1] and piece_type == piece["board"][x[0]][x[1]][0]:#first checks if not in same team the nchecks if its the same piece
                '''checks that the iterated place where they can move is on a different team from the selected piece. and then it checks if the type of piece selected is the same as the type of peice as the iterated place where they can move ( only acitvates if both apply)'''
                return "king in check"
            



    return legal_moves#return the list of legal moves if no other list was returned





def starting_actions():
    global piece, redo_undo, options
    clear()
    piece = {"possible move indexes" : [],#define the piece variable, a dictionary with many lf the lists and keeps track of most claculations
        "current index" : [],
        "can castle": {0:{7:True,0:True},7:{7:True,0:True}},
        "passant capture" : [],
        "passant target" : [],
        "moved pawn" : False,
        "turn" : "2",
        "castling indice" : {0: [1,3], 7: [4,7]},
        "rook location post castling" : [],
        "h": [[2,1],[-2,1],[2,-1],[-2,-1],[1,2],[1,-2],[-1,2],[-1,-2]],
        "k" :[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]],
        "king in check" : [],
        "click counter post mate" : 0,
        "RESIGN?" : False,
        "DRAW?" : False,
        "info" : False,
        "piece list" : [],
        "counter" : 0,
        "old board" : [],
        "repitition" : {},
        "switch highlight" : False,
        "capture" : True,
        "sound" : "",
        "settings" : False,
        "promote" : False,
        "promote happened" : False,
        "pause" : False,
        "direction" : 1,
        "board" : [
    ["r1", "h1", "b1", "k1", "q1", "b1", "h1", "r1"],
    ["p1", "p1", "p1", "p1", "p1", "p1", "p1", "p1"],
    ["  ", "  ", "  ", "  ", "  ", "  ", "  ", "  "],
    ["  ", "  ", "  ", "  ", "  ", "  ", "  ", "  "],
    ["  ", "  ", "  ", "  ", "  ", "  ", "  ", "  "],
    ["  ", "  ", "  ", "  ", "  ", "  ", "  ", "  "],
    ["p2", "p2", "p2", "p2", "p2", "p2", "p2", "p2"],
    ["r2", "h2", "b2", "k2", "q2", "b2", "h2", "r2"]],
    "opposite team" : {"1":"2","2":"1"},
    "captured" : "  ",
    "captured list" : {"2": [], "1": [] ," ": []},



    }
    piece["empty board"] = [["" for i in i1] for i1 in piece["board"]]
    check_castle()
    dark()

    piece["repitition"][position_key()] = 1
    
    redo_undo = {"forward": [],"backward": []}
    piece["old board"] = copy.deepcopy(piece["board"])#makes a tuple of tuples of the piece["board"]

    board_undo()

    bgcolor(piece["bg color"])

    if options[8][1]:
        play_sound("game-start.mp3")
    return


def dark():
    if options[1][1]:
        piece["board color"] = ["snow3", "gray30"]#this list dictates the alternating colors which the piece["board"] will feature 
        piece["bg color"] = "gray10"
        piece["highlight color"] = "lightsteelblue4"
        piece["resign draw info color"] = ["firebrick4","gray30","black","gray40"]
        piece["move highlight color"] = ["black","gray70"]
        piece["differencial color"] = ["gray60","black"]
        piece["arrow color"] = "grey50"
        piece["team bar color"] = ["gray40","slate gray"]
        piece["setting color"] = ["black","white"]
        piece["confirm"] = ["black","white"]
        piece["pause color"] = ["dark slate gray", "teal"]
        piece["game over title"] = ["black","white"]
        piece["promote color"] = "lightsteelblue3"
    else:
        piece["board color"] = ["burlywood4", "light yellow"]
        piece["bg color"] = "burlywood1"
        piece["highlight color"] = "light cyan"
        piece["resign draw info color"] = ["red","gray70","black","white"]
        piece["move highlight color"] = ["black","white"]
        piece["differencial color"] = ["white","black"]
        piece["arrow color"] = "white"
        piece["team bar color"] = ["white","sandy brown"]
        piece["setting color"] = ["white","black"]
        piece["confirm"] = ["white","black"]
        piece["pause color"] = ["lemon chiffon", "tan"]
        piece["game over title"] = ["white","black"]
        piece["promote color"] = "tan2"

print("*if any visual errors occur, click the 'R' key to refresh the screen.")
options = [["team number",True,0],["dark",False,1],["highlight possible moves",True,2],["allow undo",True,3],["show material difference",True,4],["show info",True,5],["allow en passant",True,6],["allow castling",True,7],["play sound effects",True,8],["highlight selected",True,9],["allow resignation",True,10],["allow draw",True,11],["auto queen",False,12],["show current move",True,13],["settings disable",False,14],["allow pause",True,15],["color king when game over", False,16],["flip board", False,17]]
pieces_icon = {'p1':["black",'♟'], 'h1':["black",'♞'], 'q1':["black",'♛'], 'k1':["black",'♚'], 'b1':["black",'♝'], 'r1':["black",'♜'],'p2':["black",'♙'], 'h2':["black",'♘'], 'q2':["black",'♕'], 'k2':["black",'♔'], 'b2':["black",'♗'], 'r2':["black",'♖'],"  ": ["black", ""]}
#pieces = {"full": [['p','pawnw.gif'], ['h','horsew.gif'], ['q','queenw.gif'], ['k','kingw.gif'], ['b','bishopw.gif'], ['r','rookw.gif']],"hollow": [['p','pawnb.gif'], ['h','horseb.gif'], ['q','queenb.gif'], ['k','kingb.gif'], ['b','bishopb.gif'], ['r','rookb.gif']],"": []}
indexes = [i for  i in ([i,i1] for i1 in range(8) for i in range(8))]# gets a list of every single tiles indexes in a nested list style
number = 40#size of the board
num_div_2 = number
num = number*2
size_div_2 = number*8
size = number*16

tracer(0)#make the screen update isntantly and the turtle move isntantly

hideturtle()#hide the turtle so that u cnt see it after it draws the board and pieces and such

up()#make it so when the turtle moves it doesnt leave a pen trail since all the drawign is done by stamping or writing the pen can be up at all times


buttons = [[385,320,30,-30,forward_backward,["forward","backward"]],
        [-320,-385,30,-30,forward_backward,["backward","forward"]],
        [-420,-620,100,-100,resign_or_draw,["RESIGN?",0]],
        [620,420,100,-100,resign_or_draw,["DRAW?",1]],
        [20,-20,-390,-430,info],
        [610,690,350,430,settings],
        [-610,-690,350,430,pause]]

starting_actions()

no_key_click = False

listen()
onkey(refresh_screen, "r")
onkey(esc_pause, "Escape")
onkey(forward_arrow, "Right")
onkey(backward_arrow, "Left")
onkey(i_info, "i")
onkey(setting_open, "s")


onscreenclick(chess,1)#the function that runs the chess function when the screen is left clicks, the coordinates of the left click are put into the function which allows all the clicking calculations

#this following code makes the screen fullscreen

screen = turtle.Screen()
screenTk = screen.getcanvas().winfo_toplevel()
screenTk.attributes("-fullscreen", True)
if screenTk.winfo_screenwidth() < 1430 or screenTk.winfo_screenheight() < 890:
    print("*warning: this game is laid out for a screen of at least 1430 by 890, some buttons may be cut off on this screen.")

done()#finishes the code with done