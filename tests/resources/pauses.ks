print "before any action, including carrier setting -> Pause on next carriage pass";
pause;
with Carrier as c:{
//    print "before first pass, after carrier setting-> Redundant with pre-carrier pause";
//    pause;
	in Leftward direction:{
		tuck Front_Needles[0:pattern_width];
	}
	print "after first pass, before next pass-> Pause on next carriage pass";
    pause;
	in Rightward direction:{
		tuck Loops;
	}
	print "pause before releasehook -> Pause on carriage pass after releasehook";
	pause;
	releasehook;
//	print "pause after releasehook -> Redundant with releasehook pause";
//	pause;
	in Leftward direction:{
		knit Front_Needles[0:pattern_width];
	}
	print "pause after leftward pass after releasehook -> Pause attached to next carriage pass";
	pause;
	in Rightward direction:{
		knit Loops;
	}
	print "pause before xfer ->> Pause attached to Xfer Pass";
	pause;
	xfer Front_Loops[1::2] across to Back bed;
	print "pause between xfers ->> Pause attached to next Xfer pass";
	pause;
	xfer Back_Loops across to Front bed;
    print "pause after xfer before leftward -> Pause on next Leftward pass";
	pause;
	in Leftward direction:{
		knit Loops;
	}
	in Rightward direction:{
		knit Loops;
	}
    print "pause before outhooks -> Pause breaks outhooks from prior rightward pass";
	pause;
}
