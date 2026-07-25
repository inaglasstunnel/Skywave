# =====================================================================
#  SKYWAVE
#  One night at a 970 kHz transmitter site in eastern Colorado.
#  DRAFT
# =====================================================================

# ---------- images ----------
image bg lot = "images/bg_lot.png"
image bg road = "images/bg_road.png"
image bg room = "images/bg_room.png"
image bg room dim = "images/bg_room_dim.png"
image bg desk = "images/bg_desk.png"
image bg panel = "images/bg_panel.png"
image bg field = "images/bg_field.png"
image bg base = "images/bg_base.png"
image bg tower = "images/bg_tower.png"
image bg beacon = "images/bg_beacon.png"
image bg dawn = "images/bg_dawn.png"
image bg logbook = "images/bg_logbook.png"
image bg title = "images/bg_title.png"

image needle = "images/needle.png"

# ---------- characters ----------
define d = Character(None, what_italic=False, what_color="#cfd4d8")
define v = Character("", what_color="#9fb4c4")          # voice on the phone
define log = Character(None, what_color="#8d8778", what_italic=True)

# ---------- state ----------
default seen = set()              # meters examined this hour
default known = set()             # facts established for the whole night
default entries = []              # what she has written in the log
default phase_dev = 0.4           # tower 2 phase deviation, degrees
default hypothesis = ""           # what she believes
default clean_test = False        # was the hour-three experiment controlled
default beacon_called = False
default sister = 0                # unsent replies composed
default hour = 0
default heard_motion = False       # heard the thing move on the receiver (not yet timed)
default counted_eleven = False     # deliberately timed the 11-second cycle
default phase_hours = set()        # the distinct hours in which the deviation was read
default ending = ""
default final_entry = ""
default joined_six = False
default phase_by_hour = {0: 0.4, 1: 1.1, 2: 1.8, 3: 2.6, 4: 2.9, 5: 3.1, 6: 3.3}

# =====================================================================
label start:
    scene black with fade
    show text "{size=76}SKYWAVE{/size}" at truecenter with Dissolve(2.0)
    pause 2.6
    hide text with dissolve
    pause 0.6
    jump dusk

# =====================================================================
label dusk:
    scene bg road with fade
    play music "audio/drive.ogg" fadein 3.0
    d "Fourteen miles of county road and then a gate."
    d "The day guy's car is already gone. It always is. Our shifts touch for zero minutes and that is the reason I applied."
    scene bg lot with dissolve
    d "Three towers, in line, four hundred and eighty feet. From the lot you can't see the tops. You see the red lights and you infer the rest."
    d "Wind out of the northwest. The grass does the thing it does."
    stop music fadeout 3.0

    scene bg room with fade
    play sound "audio/door.ogg"
    play music "audio/hum.ogg" fadein 2.0 loop
    d "Inside it's ninety-one degrees and loud. The blowers run all night. You stop hearing them in about four minutes and then you never hear them again until they stop."
    d "There's a note on the desk in Ray's handwriting."
    log "BLOWER 2 SOUNDS ROUGH"
    d "That's the whole note. That's the conversation we have."
    d "Sunset is 7:41. At 7:41 the pattern changes."

    scene bg panel with dissolve
    d "At night this station is not allowed to be the same station. Daytime we're non-directional — a circle, more or less, out to about sixty miles."
    d "At night the sky starts reflecting and a circle would land on somebody else's frequency in Nebraska. So at sunset I throw the transfer and the array goes directional. Three towers, phased. The signal stops being a circle and becomes a shape."
    d "The shape is why the antenna monitor exists. It watches the phase and current on each tower and tells me the pattern is still the pattern."
    d "7:41."
    play sound "audio/relay.ogg"
    d "Contactors. The building notices."
    pause 0.8
    d "Tower one, on tolerance. Tower three, on tolerance."
    d "Tower two reads plus one point four degrees."
    d "Tolerance is plus or minus three, so it's nothing. I trim it back to plus point four out of tidiness, and it stays."
    d "For about a minute it stays."
    pause 0.6
    d "Then it's at plus one point one again, and I write down the reading I have, which is what you do."

    scene bg desk with dissolve
    d "My phone has one bar out here, which is one more than I'd prefer."
    "{i}KARA:{/i} mom asked if you're coming at thanksgiving. i said i didn't know. am i wrong"
    d "I type: {i}not wrong.{/i}"
    d "I look at it. I delete the period. I look at it."
    $ sister += 1
    d "I put the phone face down on the desk."
    jump hour_one

# =====================================================================
label hour_one:
    $ hour = 1
    $ seen = set()
    scene bg room with fade
    d "Eight o'clock. Top of the hour."
    d "Legally I have to identify the station. Call sign, community of license, that's the whole requirement and I have never once added a word to it."
    play sound "audio/mic.ogg"
    d "\"KRDL, Vernon.\""
    stop sound
    d "Four syllables. That's the shift's speaking, more or less — six of those a night, on the hour, and the day guy's note, and nothing else that uses your voice."
    d "I used to do six hours of overnight on a station in Grand Junction. Just talk, into a room like this one, to whoever was up. I was good at it. Then it automated and the talking went to a hard drive in a rack, and I found I didn't have an argument for why it shouldn't."
    d "So now I run the transmitter, where the requirement is four syllables, and I meet it exactly."
    pause 0.5
    d "Now the readings."

    call meters("Hourly readings. Tap an instrument to take it.") from _c_m1

    # first log entry
    call log_entry from _c_l1

    d "The book goes back in the drawer on top of the one from last year, which is on top of the one before that."
    d "The drawer is full. There's a cabinet."
    jump hour_two

# =====================================================================
label hour_two:
    $ hour = 2
    $ seen = set()
    scene bg logbook with fade
    d "The cabinet goes back to 1961."
    d "I am not looking for anything. It's nine o'clock at night in a metal building and the alternative is my phone."
    d "The old ones are better made. Cloth boards, ruled columns, everything in fountain pen up until about 1974."
    d "Every log is the same log. Time, plate voltage, plate current, common point, tower one, tower two, tower three, tower light status. Initials."
    d "You aren't supposed to editorialize. It's a federal document. The form does not have a column for anything else."
    pause 0.6
    d "March 1961. A hand I don't know. Down the 1 a.m. line, in the margin past the last column, one word."
    log "Nothing."
    d "November 1968. Different hand. Same margin."
    log "Nothing."
    d "1972. 1984 — ballpoint by then. 1991. 2003, in pencil, which is against procedure."
    log "Nothing."
    d "Six hands. Sixty years. Always in the margin, never in a column, always somewhere in the small hours."
    d "None of them wrote anything else. Not one."
    pause 0.8
    d "I want to be accurate about my reaction, because I've thought about it since."
    d "I didn't feel watched. I felt {i}filed.{/i}"

    scene bg desk with dissolve
    d "There's a receiver on the bench for checking our own signal. It also tunes the rest of the band, which at night is a different band than it is in daylight."
    d "After dark the D layer goes away and everything on the AM dial starts bouncing off the sky."
    d "1230. 1340. 1490. The graveyard channels — a hundred little stations on the same frequency, all of them fifty miles apart in the day and all of them on top of each other at night."
    play music "audio/band.ogg" fadein 2.0
    d "A farm report from somewhere that is not having our weather. Two seconds of a hymn. A man selling a mattress in what I think is Iowa. Somebody's ball game. Spanish, then not."
    d "They fade in and out on a slow cycle, all of them at once and each on its own schedule. That's selective fading. The signal is arriving by two paths at slightly different times and the paths take turns cancelling each other."
    d "It sounds like a room full of people politely interrupting."
    stop music fadeout 4.0
    pause 0.5
    d "I check our own carrier last. 970. Us."
    d "Clean. Loud. Boring."
    d "Underneath it — and I want to be careful here, because a receiver this cheap makes its own noise — there is a thing at the very bottom of the audio. It comes up and it goes back down, and it isn't steady."
    d "I could time it. I have a second hand and eleven hours of nobody. All it would take is deciding the margin of a federal log is a place I'm willing to write in."
    $ heard_motion = True

    call meters("Ten o'clock readings.") from _c_m2
    call log_entry from _c_l2
    jump hour_three

# =====================================================================
label hour_three:
    $ hour = 3
    $ seen = set()
    scene bg room with fade
    d "One a.m."
    d "Tower two is at plus two point six. Tolerance is three."
    d "At plus three I am out of compliance and the pattern is not the pattern and this station is putting signal somewhere it does not have a license to put signal."
    d "I have four instruments, a logbook, and eleven hours of nobody."
    pause 0.5
    d "So I'm going to find out what it depends on."

    menu:
        "(A test. What do I change?)"

        "Cut the audio. Carrier only. Ten minutes, timed.":
            $ clean_test = True
            $ known.add("carrier_test")
            d "I pull the program feed. The carrier stays up — we're still transmitting, there's just nothing riding on it."
            d "Dead air on 970 for ten minutes. If anybody's listening at one in the morning they'll assume we went down."
            d "I take a reading every sixty seconds and write all ten in the margin, which by now is where I keep the real log."
            pause 0.6
            d "Plus two point six. Two point six. Two point six. Two point six."
            d "Two point six, ten times."
            d "It doesn't move. Not a hundredth."
            $ known.add("carrier_flat")
            d "Then I put the audio back."
            play sound "audio/mic.ogg"
            d "Plus two point seven inside forty seconds."
            $ known.add("mod_climbs")
            stop sound

        "Cut the audio for thirty seconds. Long enough to see.":
            d "Thirty seconds of dead air. I watch the needle the whole time."
            d "It doesn't move, but it also doesn't move much in any thirty seconds I've watched tonight, so I've learned the shape of my own impatience and not much else."
            d "Audio back up. Two point six, still. Then two point seven, maybe four minutes later, maybe six. I didn't write the time down, which is the part I'll be annoyed about later."

        "Cut power to the night minimum. Fewer volts, smaller everything.":
            d "I bring the plate voltage down. Common point current drops. The whole array gets quieter."
            d "Tower two goes to plus one point nine."
            d "I bring the power back up and it comes back to plus two point six over about a minute."
            d "So: it tracks power. Or it tracks current. Or it tracks the field. Or the phase reading itself is just proportional to power in a way that means nothing at all, which — thinking about it in the chair with the blowers going — is exactly what I'd expect a phase bridge to do."
            d "I changed two things at once and got an answer that fits everything. That's not an answer."

        "Nothing. Just take readings every ten minutes and write them all down.":
            $ known.add("timeseries")
            d "No intervention. Six readings, ten minutes apart, all of them in the margin with the time beside them."
            d "2.6, 2.6, 2.7, 2.6, 2.7, 2.7."
            d "It goes up when I talk. Not every time. I said the one o'clock ID and it went up. I coughed and it didn't."
            d "I don't have enough of it. But I have the shape of a question, which I did not have at midnight."

    call meters("Take the readings.") from _c_m3

    # --- conclusion: gated on the quality of the test ---
    d "So what do I write."

    menu:
        "(What do I actually believe?)"

        "It responds to modulation. The carrier alone does nothing." if "carrier_flat" in known:
            $ hypothesis = "modulation"
            $ known.add("understands")
            d "Ten minutes of carrier and it sat perfectly still. Forty seconds of program and it moved."
            d "It isn't the power. It isn't the tower. It's whether there's anything {i}on{/i} the signal."
            d "I write that in the margin in a sentence, which is the first sentence anyone has written in this book since 1961."

        "Something is loading tower two and it goes up when I talk." if "timeseries" in known:
            $ hypothesis = "modulation_weak"
            d "Six readings and a suspicion. It moves when there's program on the carrier."
            d "I'd want another night of it. I write it down as a maybe, with the times, so the next person has the times."

        "It's the wind. Guy wires load the tower; the northwest wind came up at nine.":
            $ hypothesis = "wind"
            d "The wind came up around nine and the drift started around nine, and a four-hundred-foot guyed structure in a crosswind is a thing that moves."
            d "It fits. I write WIND in the column and I feel the specific relief of a tidy answer."

        "Thermal. Everything in here is ninety degrees and drifting.":
            $ hypothesis = "thermal"
            d "Phasing components drift with temperature and the building is an oven. Blower two is rough. Ray wrote it down himself."
            d "I write TEMP DRIFT — MONITOR and the relief is the same relief."

        "I don't know. Write down that I don't know.":
            $ hypothesis = "unknown"
            $ known.add("honest")
            d "I don't have a mechanism. I have a number that gets bigger and a lot of things it isn't."
            d "I write: NO CAUSE ESTABLISHED. READINGS APPENDED."
            d "It's the least satisfying thing on the page and the only completely true thing in the book."

    call log_entry from _c_l3
    jump hour_four

# =====================================================================
label hour_four:
    $ hour = 4
    $ seen = set()
    scene bg room dim with fade
    d "Two in the morning. The studio line rings."
    d "The studio line at two in the morning forwards out here, and it rings maybe six times a year, and it is always somebody who wants a song."
    play sound "audio/phone.ogg"
    d "\"KRDL.\""
    v "Oh — hi. Hi. Sorry. Are you — is this the actual station or is this a machine."
    d "\"It's the transmitter. I'm the operator.\""
    v "Okay. Okay, good. Um. This is going to sound stupid."
    d "\"Go ahead.\""
    v "I'm in Bemidji. Minnesota. I do — it's a hobby, I log distant stations at night, I've got a loop antenna in the yard and I write down what I catch. I've had you for about an hour and a half. You're a new one for me, so I recorded it."
    v "There's something under your signal."
    pause 0.5
    d "\"Under it.\""
    v "Underneath. Not in the audio, it's — okay, when nobody's talking, your carrier's clean. It's a nice carrier. But when the announcer talks, there's something in the bottom of it that comes up."
    v "It goes up and it comes back down. It's not hum, hum's steady. It's, like, it breathes."
    d "\"How long.\""
    v "How long what?"
    d "\"How long does it take to go up and come back down.\""
    v "...I don't know, I'd have to — hang on, I've got the file open. Okay. Um. It's about eleven seconds up and eleven back? Roughly. That's eyeballing the waveform."
    if counted_eleven:
        d "I counted that same number against the second hand four hours ago and a thousand miles from him."
        $ known.add("independent")
    d "\"That's useful. Thank you.\""
    v "Is it — should I not have called? Is this a thing you know about?"
    d "There's a version of this call where I say yes, it's a known artifact, thank you for your interest in KRDL. It would take four seconds and he'd hang up happy."
    d "\"It's a thing I'm looking at tonight.\""
    v "Oh. Okay. That's — okay, that's actually kind of great, I've never called a station about something real before."
    v "Do you want the file? I can email it. I've got a — I mean it's a WAV, it's nothing fancy."
    d "\"Yes.\""
    v "Cool. Cool. Okay, I'll — what's your — sorry, is there an address that isn't the request line?"
    d "I give him the engineering address. He reads it back to me twice."
    v "Alright. Well. Good luck with it. Sorry if I — it's two in the morning and I called a stranger about a noise, so."
    d "\"You called about data.\""
    v "Ha. Yeah. Okay. Take care."
    stop sound
    pause 0.8
    d "He knew less than me. He was a thousand miles away with a wire in his yard and he knew less than me, and he is the only other person alive who knows about it."

    if hypothesis == "wind" or hypothesis == "thermal":
        d "The wind doesn't get into the modulation."
        d "Neither does the temperature of a phasor cabinet in Colorado."
        d "Whatever it is, it is riding out on the signal, and it is in Minnesota."
        $ known.add("contradiction")
        menu:
            "(My answer was wrong. Do I write that down?)"
            "Strike WIND. Write what he told me instead.":
                $ hypothesis = "unknown"
                $ known.add("honest")
                $ known.add("understands")
                d "I put a single line through it. You don't erase in a log; you strike it and initial it, so the wrong answer stays legible forever with your initials next to it."
                d "Under it I write what he heard and where he heard it from."
            "Leave it. He's a hobbyist with a coat hanger in his yard.":
                d "There's a whole paragraph available to me about amateur equipment and confirmation bias and I compose most of it sitting there."
                d "I don't write any of it down. I don't strike the WIND either."

    # --- the 1961 hand ---
    scene bg logbook with dissolve
    d "I go back to the cabinet."
    d "1961, March, the first {i}Nothing.{/i} I want to see if that hand did it twice."
    d "It did it once. But four pages later, at the bottom of the sheet where the ruling runs out, it did something else."
    pause 0.6
    log "To whoever has this chair —"
    log "I am not going to write down what I think, because this book is a federal document and I would be asked to explain it, and I can't."
    log "So instead: it is 3:40 in the morning, the wind is out of the northwest, and I am twenty-four years old."
    log "I don't know what you'll have out here by the time you read this. I hope it's better. I hope somebody's out here at all."
    log "It's a long night and it is worth telling someone you were in it."
    log "— H. R. Garrity, 3:40 a.m."
    pause 1.0
    d "He doesn't explain a single thing. He didn't have anything to explain with."
    d "He just states that he was present, at 3:40 in the morning, in this chair, in this wind."
    d "I sit with that for a while and the blowers go and tower two reads plus two point nine."
    $ known.add("garrity")

    call meters("Three o'clock readings.") from _c_m4
    call log_entry from _c_l4
    jump hour_five

# =====================================================================
label hour_five:
    $ hour = 5
    $ seen = set()
    scene bg field with fade
    d "Four a.m. Plus three point one."
    d "Out of tolerance. I am now operating a station that is not the station on the license."
    d "The correct procedure is to reduce power or go off until the fault is corrected. The correct procedure is extremely clear."
    pause 0.5
    d "I go outside instead."
    play music "audio/wind.ogg" fadein 3.0
    d "It's thirty-eight degrees and the wind hasn't let up. The guy wires make a sound out here that isn't in any manual."
    d "It's vortex shedding — the air comes off a round cable and sheds little rotating pockets at a frequency that depends on the wind speed and the diameter, and the cable sings that frequency. It's arithmetic. You could calculate it."
    d "It sounds like a woman humming two rooms away and it is completely explicable and both of those things are true at once."
    pause 0.6
    scene bg tower with dissolve
    d "Tower two."
    d "The base insulator is a stack of white porcelain about the size of a beer keg and everything above it is at a potential that would take your arm off. You do not touch a series-fed tower. You do not lean the ladder on it. There is a fence."
    d "Nothing on the fence. Nothing at the base. The insulator's clean. No birds, which — there are always birds."
    d "Four hundred and eighty feet of steel going up into nothing, and at the top, the red light."
    scene bg beacon with dissolve
    pause 0.8
    d "Which is off."
    pause 0.6
    d "And then on."
    d "And then off for about eleven seconds, and then on."
    stop music fadeout 4.0
    pause 0.8
    d "I have had a sentence ready for every single thing that has happened out here tonight. That's the job, that's the margin, that's how I've kept it at arm's length since 7:41."
    d "I stand in the cold and wait for the one that goes here."
    d "Eleven seconds, up and down, the same as the number in my margin and the number in a file in Minnesota, four hundred and eighty feet in the air now, and I —"
    pause 0.6
    d "There isn't one. My mouth is open and there is nothing in it."

    scene bg room with fade
    d "A tower light out is not a spooky thing. A tower light out is an aviation hazard and there is a rule with a number on it."
    d "If the beacon fails and I can't fix it, I have thirty minutes to notify Flight Service, and then I notify them again every day until it's repaired, and if I don't, this station gets a fine that has a comma in it."
    d "It is 4:12."

    menu:
        "(Thirty minutes.)"

        "Call it in. Read the numbers to a stranger.":
            $ beacon_called = True
            $ known.add("spoke")
            play sound "audio/phone.ogg"
            d "It rings twice and a man in Denver says a string of syllables that resolves, about a half-second late, into a greeting."
            d "\"This is KRDL, Vernon, Colorado. I'm reporting an obstruction light outage. Tower two of three.\""
            d "He asks for the antenna structure registration number. I read it off the placard. He reads it back. I confirm it."
            d "He asks the nature of the outage. There's a category for {i}extinguished{/i} and a category for {i}improperly displayed{/i} and I stand there for a second holding a phone."
            d "\"Intermittent,\" I say. \"It's cycling. About eleven seconds.\""
            d "\"Eleven seconds,\" he says, writing it. \"Copy. Any idea on repair?\""
            d "\"Not tonight.\""
            d "\"Alright. You're logged at 4:14 Mountain. Call us daily until it's fixed.\""
            d "And that's it. That's the call."
            stop sound
            pause 0.5
            d "Forty seconds of speaking to a person, in the only register I have, about a fact."
            d "I sat there afterward with my hand still on the phone and noticed that my heart was going, and that I was — this is the accurate word — {i}exhilarated{/i}, about having read a number to a man in Denver."
            d "That is the state I am in. I want it on the record that I noticed."

        "Don't. Watch it for a while first.":
            d "I don't call."
            d "I stand at the window and watch a four-hundred-foot tower blink at eleven seconds when it is supposed to blink at forty flashes a minute, and I let the thirty minutes run."
            d "There's a plane somewhere. There's always a plane somewhere. That's the actual argument and I know it while I'm not making the call."
            d "At 4:44 I look at the clock and understand that I have chosen, and that not choosing was the choosing."

    call meters("Four o'clock. Last full set before sunrise.") from _c_m5
    call log_entry from _c_l5
    jump dawn

# =====================================================================
label dawn:
    $ hour = 6
    scene bg room dim with fade
    d "Five thirty. Sunrise is 5:47 and at 5:47 the pattern goes back to a circle and the night is administratively over."
    d "Plus three point three."
    d "The beacon is doing eleven seconds."
    d "In seventeen minutes the D layer comes back and the sky stops reflecting. Everything I heard on the graveyard channels tonight will be gone by six — not quieter, {i}gone{/i}, the paths simply close."
    d "The man in Bemidji will lose us around the same time. He'll have a WAV file and a station he can't hear anymore."
    pause 0.6
    d "There is one more legally required identification at the top of the hour, and then the day."

    scene bg panel with dissolve
    d "Five fifty-nine."
    play sound "audio/mic.ogg"

    menu:
        "(The microphone is open.)"

        "\"KRDL, Vernon.\"":
            $ ending = "comply"

        "Say something true. It's going a thousand miles and the path closes in ten minutes." if "understands" in known:
            $ ending = "speak"

        "Take the carrier down. Don't give it anything." if "understands" in known:
            $ ending = "refuse"

        "\"KRDL, Vernon.\" And then keep the microphone open a moment longer.":
            $ ending = "hold"

    stop sound

    if ending == "comply":
        d "\"KRDL, Vernon.\""
        d "Four syllables, the same four, the ninth time tonight if you count the one I did at sign-on."
        d "The needle goes to plus three point four and comes back to plus three point three."
        d "I close the microphone."
        d "It is the correct execution of the requirement. There is no part of it anyone could criticize."

    elif ending == "hold":
        d "\"KRDL, Vernon.\""
        d "And then I don't close it."
        d "Open microphone, no program, six in the morning on a clear channel with the sky still up. Whatever I say next goes to five states. That's the most anyone has been able to hear me in months and it took the ionosphere to arrange it."
        d "I have the whole thing ready. I've had it ready since about three."
        pause 0.5
        d "I sit there with the mic open and my hand on it and I don't say it."
        d "Eleven seconds. I know it's eleven because I count, because counting is the one thing I've proven I can do out here."
        d "Then I close it."
        d "The needle moved the entire time. It doesn't care whether there are words on the breath. Neither, it turns out, do I — I just wanted to sit for eleven seconds inside the fact that I could."

    elif ending == "speak":
        d "\"KRDL, Vernon.\""
        d "That's the requirement. The requirement is satisfied. Everything after this is mine."
        pause 0.6
        d "\"It's five fifty-nine in the morning and this is a transmitter site fourteen miles outside of Vernon, Colorado. There's one person here. There's one person here every night.\""
        d "The needle climbs while I talk. I am watching it climb while I talk. That's the arrangement and I understood it four hours ago."
        d "\"If you're getting this in Minnesota or Iowa or wherever the sky's putting us this morning — you're hearing it because the ionosphere is doing something at this exact hour that it won't be doing in ten minutes. This doesn't reach you in the daytime. It can't. There is no version of this you get at noon.\""
        d "\"So: somebody was here. Somebody was awake out here all night with the readings and the wind, and you were out there, and for about four hours the path was open.\""
        d "\"That's all. KRDL, Vernon.\""
        pause 0.8
        d "Plus three point six."
        d "Nothing answers. I want to be exact about that, because I have thought about it a great deal since and the temptation to remember it differently is enormous."
        d "Nothing answered. It was never listening. It responds to modulation the way a sail responds to wind — completely, and without any interest in the boat."
        d "I said it anyway. That was the entire point of saying it."

    else:
        d "I don't identify."
        d "I pull the plate breaker and four hundred and eighty feet of steel stops being a transmitter and becomes a large cold object in a field."
        play sound "audio/off.ogg"
        pause 1.0
        d "The blowers wind down. The building gets quiet in a way I have never heard it, and I've been coming out here for eleven months."
        d "Tower two goes to plus zero point zero, because with no carrier there is no phase to deviate, because there is nothing to measure."
        d "I am off the air without authorization at six in the morning, which is a violation with a number, and I'll write it up, and there will be a conversation."
        d "It worked. Whatever it wanted, it doesn't get it from a dead tower."
        d "And I sat in the quiet I'd made and understood, with total clarity and about four hours too late, that I have been doing exactly this since March."
        d "Nothing gets out. Nothing gets in. Nothing to measure."

    # ---------------- the last entry ----------------
    scene bg logbook with fade
    pause 0.5
    d "The log is open. The 6:00 line is ruled and empty."
    d "Time. Plate voltage. Plate current. Common point. Tower one, tower two, tower three. Tower light status. Initials."
    d "I fill in the columns, because they're facts, and the facts are the job."
    pause 0.6
    d "And then the margin."
    d "Six hands in sixty years have written one word in this margin. I have H. R. Garrity's paragraph four inches from my elbow and I know exactly what it cost him to break the form."
    pause 0.8

    python:
        final_entry = renpy.input("", length=72, default="", allow=" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,'\"—-—?!:;()/")
        final_entry = final_entry.strip()
        joined_six = (final_entry == "" or final_entry.lower().rstrip(".") == "nothing")

    if final_entry == "":
        $ final_entry = "Nothing."

    log "[final_entry]"
    pause 1.0
    d "I initial it. D.M., 6:04 a.m."
    if joined_six:
        d "Seven hands, now."
    else:
        d "Whatever that is, it's in a federal document, in ink, and it stays."
    $ entries.append("final")

    # ---------------- sunrise ----------------
    scene bg dawn with fade
    play music "audio/dawn.ogg" fadein 4.0
    d "5:47 was seventeen minutes ago and the light is already wrong for night."
    d "The D layer is coming back. It's a layer of the atmosphere that only exists in daylight, and it absorbs everything on this band, and by seven o'clock the sky above eastern Colorado will be a ceiling instead of a mirror."
    d "The graveyard channels are already going. Bemidji's gone. Iowa's gone."
    d "Whatever the path was, it closed."
    pause 0.8
    d "In daylight the phase bridge on tower two reads plus zero point two, which is nothing, which is within tolerance, which is what it will read every time anyone checks it at ten in the morning for the rest of the year."
    d "There is no evidence. There has never been any evidence. That's not a mystery, that's just the ionosphere; it's in the first chapter of any book on propagation."
    d "The night is not reproducible. It closes every dawn and it has closed every dawn since 1961 and six other people wrote one word about it and went home."
    pause 0.6

    scene bg lot with dissolve
    d "Ray's car comes up the county road at 6:40 like it does."
    d "He'll do days. He'll read my columns, which are correct. He may or may not read the margin."
    d "The beacon is on. Steady. Forty flashes a minute, the way it's supposed to."

    scene bg road with dissolve
    stop music fadeout 5.0
    d "Fourteen miles back."
    if ending == "speak" or ending == "hold" or not joined_six:
        d "At the gate I take out my phone."
        d "{i}not wrong. i'll come.{/i}"
        d "I send it before I can look at it twice, which is the only method I've ever found that works."
    else:
        d "At the gate I take out my phone and read the message I typed at 7:50 last night and never sent."
        d "{i}not wrong{/i}"
        d "I put it back in my pocket. There's tonight. There's always tonight; it's a nightly job."
    pause 1.0

    scene black with fade
    pause 1.2
    show text "{size=64}SKYWAVE{/size}" at truecenter with Dissolve(2.0)
    pause 3.0
    hide text with dissolve
    pause 0.8
    return

# =====================================================================
#  REUSABLE: the instrument panel
# =====================================================================
label meters(prompt="Readings."):
    scene bg panel with dissolve
    $ _done = False
    while not _done:
        $ _pd = phase_by_hour.get(hour, 0.4)
        call screen meters_panel(prompt, _pd, hour, seen)
        $ _pick = _return

        if _pick == "close":
            $ _done = True

        elif _pick == "plate":
            $ seen.add("plate")
            d "Plate voltage steady. Plate current steady."
            d "The transmitter itself does not have an opinion about tonight."

        elif _pick == "common":
            $ seen.add("common")
            d "Common point is where the array's current is measured before it's split among the three towers. It's the number that says how much we are actually putting out."
            d "On the licensed value, to the hundredth. It has not moved all night."
            $ known.add("power_steady")

        elif _pick == "phase":
            $ seen.add("phase")
            d "Tower one: reference. Tower three: minus point two."
            d "Tower two: plus [_pd] degrees."
            $ known.add("phase_seen")
            $ phase_hours.add(hour)
            if _pd >= 3.0:
                d "Tolerance is three."

        elif _pick == "ratio":
            $ seen.add("ratio")
            d "Tower two is drawing slightly more current than its ratio allows. Slightly. The kind of slightly you would blame on the instrument."
            d "Something is loading that tower. This is what a loaded tower looks like from in here — it takes more current and it shifts phase, and you never see the thing that's loading it, you see two numbers."
            $ known.add("loading")

        elif _pick == "listen":
            $ seen.add("listen")
            play music "audio/carrier.ogg" fadein 1.0 loop
            d "Our own carrier. Clean, loud, boring, with the overnight bed on it."
            d "And underneath, at the very bottom of the audio, the thing that comes up and goes back down."
            $ heard_motion = True
            if hour < 2 or counted_eleven:
                d "I just listen to it for a while. I don't count."
                stop music fadeout 3.0
            else:
                d "This time I get the second hand and count under my breath. Four minutes of it."
                d "Eleven seconds up. Eleven seconds down. Then twice more, to be sure of the number before I trust it to ink."
                $ counted_eleven = True
                stop music fadeout 3.0
                d "I write 11 SEC in the margin, which I have never done, and then I sit and look at the fact that I used the margin."
    return


# =====================================================================
#  REUSABLE: the log entry
# =====================================================================
label log_entry:
    scene bg logbook with dissolve
    d "The book. The [hour]:00 line."
    menu:
        "(What goes in it?)"

        "The columns. Nothing else.":
            $ entries.append("columns")
            d "Time, voltage, current, common point, three towers, light status, initials."
            d "It takes ninety seconds and it is a complete and truthful record of everything the form asks for."

        "The columns, and the phase deviation with the time beside it." if len(phase_hours) >= 2:
            $ entries.append("phase")
            $ known.add("logged_phase")
            d "I put the deviation in the tower two column where it belongs, and then the time, in the margin, where it does not."
            d "Times are how you find a period. Whoever reads this can find the period if there is one."

        "The columns, and the eleven-second cycle." if counted_eleven:
            $ entries.append("period")
            $ known.add("logged_period")
            d "11 SEC, in the margin, with the hour beside it."
            d "It's the most specific true thing I have."

        "The columns, and that tower two is being loaded." if "loading" in known:
            $ entries.append("loading")
            $ known.add("logged_loading")
            d "TWR 2 LOADED — CAUSE UNKNOWN."
            d "Loaded is an engineering word and it commits me to almost nothing, which is why I can write it in ink."

        "\"Nothing.\" In the margin.":
            $ entries.append("nothing")
            d "One word, in the margin, past the last column."
            d "It takes less time than any other thing I could have written and it is not, strictly speaking, false."

    return
