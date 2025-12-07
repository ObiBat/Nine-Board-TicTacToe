/*********** Declaration*******
I hereby certify that no part of this assignment has been copied from
any other student’s work or from any other source. No part of the
code has been written/produced for me by another person or copied
from any other source.
I hold a copy of this assignment that I can produce if the original
is lost or damaged.
**************************/


//  Created by Otgonbileg Batbileg
//  SID :22037760

#include <iostream>
#include <iomanip>
#include <string>
#include <ctime>
#include <cstring> // For strcmp

using namespace std;


#include "NBGame.h"

int main(int argc, char* argv[]) {
    NBGame game;

    if (argc > 1 && strcmp(argv[1], "--api") == 0) {
        game.startAPI();
    } else {
        game.start();
    }

    return 0;

}
