import os, sys, argparse, math, base64, zlib, struct

if sys.version_info < (3,0):
    range = xrange

vertices = []
numVertices = [1152, 0]
vertices_base64 = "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"
triangles = [[ 0, 1, 72, 1, 73, 72, 36, 108, 37, 37, 108, 109, 1, 2, 73, 2, 74, 73, 37, 109, 38, 38, 109, 110, 2, 3, 74, 3, 75, 74, 38, 110, 39, 39, 110, 111, 3, 4, 75, 4, 76, 75, 39, 111, 40, 40, 111, 112, 4, 5, 76, 5, 77, 76, 40, 112, 41, 41, 112, 113, 5, 6, 77, 6, 78, 77, 41, 113, 42, 42, 113, 114, 6, 7, 78, 7, 79, 78, 42, 114, 43, 43, 114, 115, 7, 8, 79, 8, 80, 79, 43, 115, 44, 44, 115, 116, 8, 9, 80, 9, 81, 80, 44, 116, 45, 45, 116, 117, 9, 10, 81, 10, 82, 81, 45, 117, 46, 46, 117, 118, 10, 11, 82, 11, 83, 82, 46, 118, 47, 47, 118, 119, 11, 12, 83, 12, 84, 83, 47, 119, 48, 48, 119, 120, 12, 13, 84, 13, 85, 84, 48, 120, 49, 49, 120, 121, 13, 14, 85, 14, 86, 85, 49, 121, 50, 50, 121, 122, 14, 15, 86, 15, 87, 86, 50, 122, 51, 51, 122, 123, 15, 16, 87, 16, 88, 87, 51, 123, 52, 52, 123, 124, 16, 17, 88, 17, 89, 88, 52, 124, 53, 53, 124, 125, 17, 18, 89, 18, 90, 89, 53, 125, 54, 54, 125, 126, 18, 19, 90, 19, 91, 90, 54, 126, 55, 55, 126, 127, 19, 20, 91, 20, 92, 91, 55, 127, 56, 56, 127, 128, 20, 21, 92, 21, 93, 92, 56, 128, 57, 57, 128, 129, 21, 22, 93, 22, 94, 93, 57, 129, 58, 58, 129, 130, 22, 23, 94, 23, 95, 94, 58, 130, 59, 59, 130, 131, 23, 24, 95, 24, 96, 95, 59, 131, 60, 60, 131, 132, 24, 25, 96, 25, 97, 96, 60, 132, 61, 61, 132, 133, 25, 26, 97, 26, 98, 97, 61, 133, 62, 62, 133, 134, 26, 27, 98, 27, 99, 98, 62, 134, 63, 63, 134, 135, 27, 28, 99, 28, 100, 99, 63, 135, 64, 64, 135, 136, 28, 29, 100, 29, 101, 100, 64, 136, 65, 65, 136, 137, 29, 30, 101, 30, 102, 101, 65, 137, 66, 66, 137, 138, 30, 31, 102, 31, 103, 102, 66, 138, 67, 67, 138, 139, 31, 32, 103, 32, 104, 103, 67, 139, 68, 68, 139, 140, 32, 33, 104, 33, 105, 104, 68, 140, 69, 69, 140, 141, 33, 34, 105, 34, 106, 105, 69, 141, 70, 70, 141, 142, 34, 35, 106, 35, 107, 106, 70, 142, 71, 71, 142, 143, 35, 0, 107, 0, 72, 107, 71, 143, 36, 36, 143, 108, 144, 145, 216, 145, 217, 216, 180, 252, 181, 181, 252, 253, 145, 146, 217, 146, 218, 217, 181, 253, 182, 182, 253, 254, 146, 147, 218, 147, 219, 218, 182, 254, 183, 183, 254, 255, 147, 148, 219, 148, 220, 219, 183, 255, 184, 184, 255, 256, 148, 149, 220, 149, 221, 220, 184, 256, 185, 185, 256, 257, 149, 150, 221, 150, 222, 221, 185, 257, 186, 186, 257, 258, 150, 151, 222, 151, 223, 222, 186, 258, 187, 187, 258, 259, 151, 152, 223, 152, 224, 223, 187, 259, 188, 188, 259, 260, 152, 153, 224, 153, 225, 224, 188, 260, 189, 189, 260, 261, 153, 154, 225, 154, 226, 225, 189, 261, 190, 190, 261, 262, 154, 155, 226, 155, 227, 226, 190, 262, 191, 191, 262, 263, 155, 156, 227, 156, 228, 227, 191, 263, 192, 192, 263, 264, 156, 157, 228, 157, 229, 228, 192, 264, 193, 193, 264, 265, 157, 158, 229, 158, 230, 229, 193, 265, 194, 194, 265, 266, 158, 159, 230, 159, 231, 230, 194, 266, 195, 195, 266, 267, 159, 160, 231, 160, 232, 231, 195, 267, 196, 196, 267, 268, 160, 161, 232, 161, 233, 232, 196, 268, 197, 197, 268, 269, 161, 162, 233, 162, 234, 233, 197, 269, 198, 198, 269, 270, 162, 163, 234, 163, 235, 234, 198, 270, 199, 199, 270, 271, 163, 164, 235, 164, 236, 235, 199, 271, 200, 200, 271, 272, 164, 165, 236, 165, 237, 236, 200, 272, 201, 201, 272, 273, 165, 166, 237, 166, 238, 237, 201, 273, 202, 202, 273, 274, 166, 167, 238, 167, 239, 238, 202, 274, 203, 203, 274, 275, 167, 168, 239, 168, 240, 239, 203, 275, 204, 204, 275, 276, 168, 169, 240, 169, 241, 240, 204, 276, 205, 205, 276, 277, 169, 170, 241, 170, 242, 241, 205, 277, 206, 206, 277, 278, 170, 171, 242, 171, 243, 242, 206, 278, 207, 207, 278, 279, 171, 172, 243, 172, 244, 243, 207, 279, 208, 208, 279, 280, 172, 173, 244, 173, 245, 244, 208, 280, 209, 209, 280, 281, 173, 174, 245, 174, 246, 245, 209, 281, 210, 210, 281, 282, 174, 175, 246, 175, 247, 246, 210, 282, 211, 211, 282, 283, 175, 176, 247, 176, 248, 247, 211, 283, 212, 212, 283, 284, 176, 177, 248, 177, 249, 248, 212, 284, 213, 213, 284, 285, 177, 178, 249, 178, 250, 249, 213, 285, 214, 214, 285, 286, 178, 179, 250, 179, 251, 250, 214, 286, 215, 215, 286, 287, 179, 144, 251, 144, 216, 251, 215, 287, 180, 180, 287, 252, 288, 289, 360, 289, 361, 360, 324, 396, 325, 325, 396, 397, 289, 290, 361, 290, 362, 361, 325, 397, 326, 326, 397, 398, 290, 291, 362, 291, 363, 362, 326, 398, 327, 327, 398, 399, 291, 292, 363, 292, 364, 363, 327, 399, 328, 328, 399, 400, 292, 293, 364, 293, 365, 364, 328, 400, 329, 329, 400, 401, 293, 294, 365, 294, 366, 365, 329, 401, 330, 330, 401, 402, 294, 295, 366, 295, 367, 366, 330, 402, 331, 331, 402, 403, 295, 296, 367, 296, 368, 367, 331, 403, 332, 332, 403, 404, 296, 297, 368, 297, 369, 368, 332, 404, 333, 333, 404, 405, 297, 298, 369, 298, 370, 369, 333, 405, 334, 334, 405, 406, 298, 299, 370, 299, 371, 370, 334, 406, 335, 335, 406, 407, 299, 300, 371, 300, 372, 371, 335, 407, 336, 336, 407, 408, 300, 301, 372, 301, 373, 372, 336, 408, 337, 337, 408, 409, 301, 302, 373, 302, 374, 373, 337, 409, 338, 338, 409, 410, 302, 303, 374, 303, 375, 374, 338, 410, 339, 339, 410, 411, 303, 304, 375, 304, 376, 375, 339, 411, 340, 340, 411, 412, 304, 305, 376, 305, 377, 376, 340, 412, 341, 341, 412, 413, 305, 306, 377, 306, 378, 377, 341, 413, 342, 342, 413, 414, 306, 307, 378, 307, 379, 378, 342, 414, 343, 343, 414, 415, 307, 308, 379, 308, 380, 379, 343, 415, 344, 344, 415, 416, 308, 309, 380, 309, 381, 380, 344, 416, 345, 345, 416, 417, 309, 310, 381, 310, 382, 381, 345, 417, 346, 346, 417, 418, 310, 311, 382, 311, 383, 382, 346, 418, 347, 347, 418, 419, 311, 312, 383, 312, 384, 383, 347, 419, 348, 348, 419, 420, 312, 313, 384, 313, 385, 384, 348, 420, 349, 349, 420, 421, 313, 314, 385, 314, 386, 385, 349, 421, 350, 350, 421, 422, 314, 315, 386, 315, 387, 386, 350, 422, 351, 351, 422, 423, 315, 316, 387, 316, 388, 387, 351, 423, 352, 352, 423, 424, 316, 317, 388, 317, 389, 388, 352, 424, 353, 353, 424, 425, 317, 318, 389, 318, 390, 389, 353, 425, 354, 354, 425, 426, 318, 319, 390, 319, 391, 390, 354, 426, 355, 355, 426, 427, 319, 320, 391, 320, 392, 391, 355, 427, 356, 356, 427, 428, 320, 321, 392, 321, 393, 392, 356, 428, 357, 357, 428, 429, 321, 322, 393, 322, 394, 393, 357, 429, 358, 358, 429, 430, 322, 323, 394, 323, 395, 394, 358, 430, 359, 359, 430, 431, 323, 288, 395, 288, 360, 395, 359, 431, 324, 324, 431, 396, 432, 433, 504, 433, 505, 504, 468, 540, 469, 469, 540, 541, 433, 434, 505, 434, 506, 505, 469, 541, 470, 470, 541, 542, 434, 435, 506, 435, 507, 506, 470, 542, 471, 471, 542, 543, 435, 436, 507, 436, 508, 507, 471, 543, 472, 472, 543, 544, 436, 437, 508, 437, 509, 508, 472, 544, 473, 473, 544, 545, 437, 438, 509, 438, 510, 509, 473, 545, 474, 474, 545, 546, 438, 439, 510, 439, 511, 510, 474, 546, 475, 475, 546, 547, 439, 440, 511, 440, 512, 511, 475, 547, 476, 476, 547, 548, 440, 441, 512, 441, 513, 512, 476, 548, 477, 477, 548, 549, 441, 442, 513, 442, 514, 513, 477, 549, 478, 478, 549, 550, 442, 443, 514, 443, 515, 514, 478, 550, 479, 479, 550, 551, 443, 444, 515, 444, 516, 515, 479, 551, 480, 480, 551, 552, 444, 445, 516, 445, 517, 516, 480, 552, 481, 481, 552, 553, 445, 446, 517, 446, 518, 517, 481, 553, 482, 482, 553, 554, 446, 447, 518, 447, 519, 518, 482, 554, 483, 483, 554, 555, 447, 448, 519, 448, 520, 519, 483, 555, 484, 484, 555, 556, 448, 449, 520, 449, 521, 520, 484, 556, 485, 485, 556, 557, 449, 450, 521, 450, 522, 521, 485, 557, 486, 486, 557, 558, 450, 451, 522, 451, 523, 522, 486, 558, 487, 487, 558, 559, 451, 452, 523, 452, 524, 523, 487, 559, 488, 488, 559, 560, 452, 453, 524, 453, 525, 524, 488, 560, 489, 489, 560, 561, 453, 454, 525, 454, 526, 525, 489, 561, 490, 490, 561, 562, 454, 455, 526, 455, 527, 526, 490, 562, 491, 491, 562, 563, 455, 456, 527, 456, 528, 527, 491, 563, 492, 492, 563, 564, 456, 457, 528, 457, 529, 528, 492, 564, 493, 493, 564, 565, 457, 458, 529, 458, 530, 529, 493, 565, 494, 494, 565, 566, 458, 459, 530, 459, 531, 530, 494, 566, 495, 495, 566, 567, 459, 460, 531, 460, 532, 531, 495, 567, 496, 496, 567, 568, 460, 461, 532, 461, 533, 532, 496, 568, 497, 497, 568, 569, 461, 462, 533, 462, 534, 533, 497, 569, 498, 498, 569, 570, 462, 463, 534, 463, 535, 534, 498, 570, 499, 499, 570, 571, 463, 464, 535, 464, 536, 535, 499, 571, 500, 500, 571, 572, 464, 465, 536, 465, 537, 536, 500, 572, 501, 501, 572, 573, 465, 466, 537, 466, 538, 537, 501, 573, 502, 502, 573, 574, 466, 467, 538, 467, 539, 538, 502, 574, 503, 503, 574, 575, 467, 432, 539, 432, 504, 539, 503, 575, 468, 468, 575, 540, 576, 577, 648, 577, 649, 648, 612, 684, 613, 613, 684, 685, 577, 578, 649, 578, 650, 649, 613, 685, 614, 614, 685, 686, 578, 579, 650, 579, 651, 650, 614, 686, 615, 615, 686, 687, 579, 580, 651, 580, 652, 651, 615, 687, 616, 616, 687, 688, 580, 581, 652, 581, 653, 652, 616, 688, 617, 617, 688, 689, 581, 582, 653, 582, 654, 653, 617, 689, 618, 618, 689, 690, 582, 583, 654, 583, 655, 654, 618, 690, 619, 619, 690, 691, 583, 584, 655, 584, 656, 655, 619, 691, 620, 620, 691, 692, 584, 585, 656, 585, 657, 656, 620, 692, 621, 621, 692, 693, 585, 586, 657, 586, 658, 657, 621, 693, 622, 622, 693, 694, 586, 587, 658, 587, 659, 658, 622, 694, 623, 623, 694, 695, 587, 588, 659, 588, 660, 659, 623, 695, 624, 624, 695, 696, 588, 589, 660, 589, 661, 660, 624, 696, 625, 625, 696, 697, 589, 590, 661, 590, 662, 661, 625, 697, 626, 626, 697, 698, 590, 591, 662, 591, 663, 662, 626, 698, 627, 627, 698, 699, 591, 592, 663, 592, 664, 663, 627, 699, 628, 628, 699, 700, 592, 593, 664, 593, 665, 664, 628, 700, 629, 629, 700, 701, 593, 594, 665, 594, 666, 665, 629, 701, 630, 630, 701, 702, 594, 595, 666, 595, 667, 666, 630, 702, 631, 631, 702, 703, 595, 596, 667, 596, 668, 667, 631, 703, 632, 632, 703, 704, 596, 597, 668, 597, 669, 668, 632, 704, 633, 633, 704, 705, 597, 598, 669, 598, 670, 669, 633, 705, 634, 634, 705, 706, 598, 599, 670, 599, 671, 670, 634, 706, 635, 635, 706, 707, 599, 600, 671, 600, 672, 671, 635, 707, 636, 636, 707, 708, 600, 601, 672, 601, 673, 672, 636, 708, 637, 637, 708, 709, 601, 602, 673, 602, 674, 673, 637, 709, 638, 638, 709, 710, 602, 603, 674, 603, 675, 674, 638, 710, 639, 639, 710, 711, 603, 604, 675, 604, 676, 675, 639, 711, 640, 640, 711, 712, 604, 605, 676, 605, 677, 676, 640, 712, 641, 641, 712, 713, 605, 606, 677, 606, 678, 677, 641, 713, 642, 642, 713, 714, 606, 607, 678, 607, 679, 678, 642, 714, 643, 643, 714, 715, 607, 608, 679, 608, 680, 679, 643, 715, 644, 644, 715, 716, 608, 609, 680, 609, 681, 680, 644, 716, 645, 645, 716, 717, 609, 610, 681, 610, 682, 681, 645, 717, 646, 646, 717, 718, 610, 611, 682, 611, 683, 682, 646, 718, 647, 647, 718, 719, 611, 576, 683, 576, 648, 683, 647, 719, 612, 612, 719, 684, 720, 721, 792, 721, 793, 792, 756, 828, 757, 757, 828, 829, 721, 722, 793, 722, 794, 793, 757, 829, 758, 758, 829, 830, 722, 723, 794, 723, 795, 794, 758, 830, 759, 759, 830, 831, 723, 724, 795, 724, 796, 795, 759, 831, 760, 760, 831, 832, 724, 725, 796, 725, 797, 796, 760, 832, 761, 761, 832, 833, 725, 726, 797, 726, 798, 797, 761, 833, 762, 762, 833, 834, 726, 727, 798, 727, 799, 798, 762, 834, 763, 763, 834, 835, 727, 728, 799, 728, 800, 799, 763, 835, 764, 764, 835, 836, 728, 729, 800, 729, 801, 800, 764, 836, 765, 765, 836, 837, 729, 730, 801, 730, 802, 801, 765, 837, 766, 766, 837, 838, 730, 731, 802, 731, 803, 802, 766, 838, 767, 767, 838, 839, 731, 732, 803, 732, 804, 803, 767, 839, 768, 768, 839, 840, 732, 733, 804, 733, 805, 804, 768, 840, 769, 769, 840, 841, 733, 734, 805, 734, 806, 805, 769, 841, 770, 770, 841, 842, 734, 735, 806, 735, 807, 806, 770, 842, 771, 771, 842, 843, 735, 736, 807, 736, 808, 807, 771, 843, 772, 772, 843, 844, 736, 737, 808, 737, 809, 808, 772, 844, 773, 773, 844, 845, 737, 738, 809, 738, 810, 809, 773, 845, 774, 774, 845, 846, 738, 739, 810, 739, 811, 810, 774, 846, 775, 775, 846, 847, 739, 740, 811, 740, 812, 811, 775, 847, 776, 776, 847, 848, 740, 741, 812, 741, 813, 812, 776, 848, 777, 777, 848, 849, 741, 742, 813, 742, 814, 813, 777, 849, 778, 778, 849, 850, 742, 743, 814, 743, 815, 814, 778, 850, 779, 779, 850, 851, 743, 744, 815, 744, 816, 815, 779, 851, 780, 780, 851, 852, 744, 745, 816, 745, 817, 816, 780, 852, 781, 781, 852, 853, 745, 746, 817, 746, 818, 817, 781, 853, 782, 782, 853, 854, 746, 747, 818, 747, 819, 818, 782, 854, 783, 783, 854, 855, 747, 748, 819, 748, 820, 819, 783, 855, 784, 784, 855, 856, 748, 749, 820, 749, 821, 820, 784, 856, 785, 785, 856, 857, 749, 750, 821, 750, 822, 821, 785, 857, 786, 786, 857, 858, 750, 751, 822, 751, 823, 822, 786, 858, 787, 787, 858, 859, 751, 752, 823, 752, 824, 823, 787, 859, 788, 788, 859, 860, 752, 753, 824, 753, 825, 824, 788, 860, 789, 789, 860, 861, 753, 754, 825, 754, 826, 825, 789, 861, 790, 790, 861, 862, 754, 755, 826, 755, 827, 826, 790, 862, 791, 791, 862, 863, 755, 720, 827, 720, 792, 827, 791, 863, 756, 756, 863, 828, 864, 865, 936, 865, 937, 936, 900, 972, 901, 901, 972, 973, 865, 866, 937, 866, 938, 937, 901, 973, 902, 902, 973, 974, 866, 867, 938, 867, 939, 938, 902, 974, 903, 903, 974, 975, 867, 868, 939, 868, 940, 939, 903, 975, 904, 904, 975, 976, 868, 869, 940, 869, 941, 940, 904, 976, 905, 905, 976, 977, 869, 870, 941, 870, 942, 941, 905, 977, 906, 906, 977, 978, 870, 871, 942, 871, 943, 942, 906, 978, 907, 907, 978, 979, 871, 872, 943, 872, 944, 943, 907, 979, 908, 908, 979, 980, 872, 873, 944, 873, 945, 944, 908, 980, 909, 909, 980, 981, 873, 874, 945, 874, 946, 945, 909, 981, 910, 910, 981, 982, 874, 875, 946, 875, 947, 946, 910, 982, 911, 911, 982, 983, 875, 876, 947, 876, 948, 947, 911, 983, 912, 912, 983, 984, 876, 877, 948, 877, 949, 948, 912, 984, 913, 913, 984, 985, 877, 878, 949, 878, 950, 949, 913, 985, 914, 914, 985, 986, 878, 879, 950, 879, 951, 950, 914, 986, 915, 915, 986, 987, 879, 880, 951, 880, 952, 951, 915, 987, 916, 916, 987, 988, 880, 881, 952, 881, 953, 952, 916, 988, 917, 917, 988, 989, 881, 882, 953, 882, 954, 953, 917, 989, 918, 918, 989, 990, 882, 883, 954, 883, 955, 954, 918, 990, 919, 919, 990, 991, 883, 884, 955, 884, 956, 955, 919, 991, 920, 920, 991, 992, 884, 885, 956, 885, 957, 956, 920, 992, 921, 921, 992, 993, 885, 886, 957, 886, 958, 957, 921, 993, 922, 922, 993, 994, 886, 887, 958, 887, 959, 958, 922, 994, 923, 923, 994, 995, 887, 888, 959, 888, 960, 959, 923, 995, 924, 924, 995, 996, 888, 889, 960, 889, 961, 960, 924, 996, 925, 925, 996, 997, 889, 890, 961, 890, 962, 961, 925, 997, 926, 926, 997, 998, 890, 891, 962, 891, 963, 962, 926, 998, 927, 927, 998, 999, 891, 892, 963, 892, 964, 963, 927, 999, 928, 928, 999, 1000, 892, 893, 964, 893, 965, 964, 928, 1000, 929, 929, 1000, 1001, 893, 894, 965, 894, 966, 965, 929, 1001, 930, 930, 1001, 1002, 894, 895, 966, 895, 967, 966, 930, 1002, 931, 931, 1002, 1003, 895, 896, 967, 896, 968, 967, 931, 1003, 932, 932, 1003, 1004, 896, 897, 968, 897, 969, 968, 932, 1004, 933, 933, 1004, 1005, 897, 898, 969, 898, 970, 969, 933, 1005, 934, 934, 1005, 1006, 898, 899, 970, 899, 971, 970, 934, 1006, 935, 935, 1006, 1007, 899, 864, 971, 864, 936, 971, 935, 1007, 900, 900, 1007, 972, 1008, 1009, 1080, 1009, 1081, 1080, 1044, 1116, 1045, 1045, 1116, 1117, 1009, 1010, 1081, 1010, 1082, 1081, 1045, 1117, 1046, 1046, 1117, 1118, 1010, 1011, 1082, 1011, 1083, 1082, 1046, 1118, 1047, 1047, 1118, 1119, 1011, 1012, 1083, 1012, 1084, 1083, 1047, 1119, 1048, 1048, 1119, 1120, 1012, 1013, 1084, 1013, 1085, 1084, 1048, 1120, 1049, 1049, 1120, 1121, 1013, 1014, 1085, 1014, 1086, 1085, 1049, 1121, 1050, 1050, 1121, 1122, 1014, 1015, 1086, 1015, 1087, 1086, 1050, 1122, 1051, 1051, 1122, 1123, 1015, 1016, 1087, 1016, 1088, 1087, 1051, 1123, 1052, 1052, 1123, 1124, 1016, 1017, 1088, 1017, 1089, 1088, 1052, 1124, 1053, 1053, 1124, 1125, 1017, 1018, 1089, 1018, 1090, 1089, 1053, 1125, 1054, 1054, 1125, 1126, 1018, 1019, 1090, 1019, 1091, 1090, 1054, 1126, 1055, 1055, 1126, 1127, 1019, 1020, 1091, 1020, 1092, 1091, 1055, 1127, 1056, 1056, 1127, 1128, 1020, 1021, 1092, 1021, 1093, 1092, 1056, 1128, 1057, 1057, 1128, 1129, 1021, 1022, 1093, 1022, 1094, 1093, 1057, 1129, 1058, 1058, 1129, 1130, 1022, 1023, 1094, 1023, 1095, 1094, 1058, 1130, 1059, 1059, 1130, 1131, 1023, 1024, 1095, 1024, 1096, 1095, 1059, 1131, 1060, 1060, 1131, 1132, 1024, 1025, 1096, 1025, 1097, 1096, 1060, 1132, 1061, 1061, 1132, 1133, 1025, 1026, 1097, 1026, 1098, 1097, 1061, 1133, 1062, 1062, 1133, 1134, 1026, 1027, 1098, 1027, 1099, 1098, 1062, 1134, 1063, 1063, 1134, 1135, 1027, 1028, 1099, 1028, 1100, 1099, 1063, 1135, 1064, 1064, 1135, 1136, 1028, 1029, 1100, 1029, 1101, 1100, 1064, 1136, 1065, 1065, 1136, 1137, 1029, 1030, 1101, 1030, 1102, 1101, 1065, 1137, 1066, 1066, 1137, 1138, 1030, 1031, 1102, 1031, 1103, 1102, 1066, 1138, 1067, 1067, 1138, 1139, 1031, 1032, 1103, 1032, 1104, 1103, 1067, 1139, 1068, 1068, 1139, 1140, 1032, 1033, 1104, 1033, 1105, 1104, 1068, 1140, 1069, 1069, 1140, 1141, 1033, 1034, 1105, 1034, 1106, 1105, 1069, 1141, 1070, 1070, 1141, 1142, 1034, 1035, 1106, 1035, 1107, 1106, 1070, 1142, 1071, 1071, 1142, 1143, 1035, 1036, 1107, 1036, 1108, 1107, 1071, 1143, 1072, 1072, 1143, 1144, 1036, 1037, 1108, 1037, 1109, 1108, 1072, 1144, 1073, 1073, 1144, 1145, 1037, 1038, 1109, 1038, 1110, 1109, 1073, 1145, 1074, 1074, 1145, 1146, 1038, 1039, 1110, 1039, 1111, 1110, 1074, 1146, 1075, 1075, 1146, 1147, 1039, 1040, 1111, 1040, 1112, 1111, 1075, 1147, 1076, 1076, 1147, 1148, 1040, 1041, 1112, 1041, 1113, 1112, 1076, 1148, 1077, 1077, 1148, 1149, 1041, 1042, 1113, 1042, 1114, 1113, 1077, 1149, 1078, 1078, 1149, 1150, 1042, 1043, 1114, 1043, 1115, 1114, 1078, 1150, 1079, 1079, 1150, 1151, 1043, 1008, 1115, 1008, 1080, 1115, 1079, 1151, 1044, 1044, 1151, 1116], [ ]]
decoration = [[ ], [ ]]

color = [7, 0]

index_base64 = 'eJylVlGL4zYQft9foXMoeCGRkyulx24SyOYWbiHbW/aWwrX0QZHHsQ5bSiU5ubTcf+9I8ia2Ex8tNcSWNDPffDMjjTJ98/7j8uXz0z3JbVnMr6bhQ/CZ5sDSMPTTEixDLbsdwZ+V2M2ipZIWpB29HLYQER5ms8jCV5s4mFvCc6YN2Flls9G7iCTzqxOcFbaA+R1bHwol6RdDDCu3BSBOCtMkSE/ab0Yj0tAdjRoyw7XYWmI0n0WOn7lJEp5Kug76Xwzlqkw4k9IbR/NpEkz+M8b6yOAyiD00SbvH5WFI1io9kL9bAveoHeisUPsbkos0BXl7prEXqc1vyGQ8/uFcmIPY5LZPWjK9EfKGjM9FW5amQm7OZN+uWtOBBpmCXjK5Y+YC/f9BzqqK5yPGrVBIEesCXSavI0zzKavTJOzJqUtovcQDPZHOoiZfV6AgqvW61doxTWrbGUkVr0rcvXQD9r4AN7w7PKRxG/L6tmUNEhMMaC1hT+4Wd59XH3+h934xDshDYnUFaNb2qoFZ+MTBG2eV9Gkg8XUnx07X1FpNF94yDt6b2O5JkoWvLWGkcAU4y7wD9ZIO6AcohdnmoAVfOXEcuZVo2FL6FbhV+sd4PCSTIRlfDwO/6/MCexdUuJZghD2gszF916eWiiyrTDfMpSqcrwl13upXr6eNVpVMvcllmDH9GRnXr14YswVeFawXw0Vdv/ozL8lCc/KsLFaZLFkJml0sA/eijis0DZbBMI7CN3I+MQePzOb06WFIfsJJpyz0N9Aq7ilKcEaZtYznrnNrVRx3acYKc6mKtdE+ByieNHBh3EadkbfjTvAunPJQgslROhi8X7wsBoPbTn7ISw4kE9pY7EAaoS34I0jWQLD8KXYF4gogsgPZ54LnxAPiqii3SltKPoAGsod6TlhReBUwLU+tc7JSDA8wffAWj6gcR5hL9wt862wNG+cQy/HoUbsHsg7jE1hiMRSLHRaHKvOzuprI1h7DDDwxMuepL7s1jN8Gwe/v4z86+T3LNW4QLVgx6bYGy2TKdPpYy2N/G1caJlH/WT2FdoSle6EhczVCB66HnVs12dJXQ9Q+YvxLE+oajxE7+O7hfev2f3h1IvjWPYgaMGAZoj2p4t3WasKvjbXRjOMmUmivVFfy2V8BK6W2cX+v9nA03BZxg2GLHe6dZzDiLziu7IVM1Z7ifXy/wztnJQw2TETAe8fpRcPvXA+vDL1m16f7nv6hTJNwYU79/7L5P+Qvs/k='

def decodeVertices():
    vertices_binary = zlib.decompress(base64.b64decode(vertices_base64))
    k = 0
    for i in range(len(numVertices)):
        current = []
        for j in range(numVertices[i] * 3):
            current.append(float(struct.unpack('=d', vertices_binary[k:k+8])[0]))
            k += 8
        vertices.append(current)

def showVTK():
    try:
        import numpy as np
        import pyvista as pv
    except ModuleNotFoundError:
        sys.stderr.write("PyVista is not installed.\n")
        sys.stderr.write("Install it in the local virtual environment with:\n")
        sys.stderr.write("  source /Users/adelmann/git/opalx/.venv-h6/bin/activate\n")
        sys.stderr.write("  python -m pip install pyvista\n")
        return 1

    vtk_file = "single_particle_ElementPositions.vtk"
    script_file = os.path.abspath(__file__)
    needs_export = not os.path.exists(vtk_file)
    if not needs_export:
        needs_export = os.path.getmtime(script_file) > os.path.getmtime(vtk_file)
    if needs_export:
        exportVTK()

    mesh = pv.read(vtk_file)
    if mesh.n_points == 0 or mesh.n_cells == 0:
        sys.stderr.write("No renderable element geometry in this file. "
                         "Some element types do not yet provide a display mesh.\n")
        return 1
    plotter = pv.Plotter()
    plotter.enable_depth_peeling()
    add_mesh_kwargs = {}
    active_scalars_name = mesh.active_scalars_name
    if active_scalars_name is not None:
        active_scalars = mesh.active_scalars
        if getattr(active_scalars, 'ndim', 0) == 2 and active_scalars.shape[1] in (3, 4):
            add_mesh_kwargs['scalars'] = active_scalars_name
            add_mesh_kwargs['rgb'] = True
            add_mesh_kwargs['preference'] = 'cell'
            unique_colors = active_scalars[:, :3].astype(float)
            if np.nanmax(unique_colors) > 1.0:
                unique_colors /= 255.0
            unique_colors = np.unique(unique_colors, axis=0)
            legend = [
                ('Other', (0.5, 0.5, 0.5)),
                ('Dipole', (1.0, 0.847, 0.0)),
                ('Quadrupole', (1.0, 0.0, 0.0)),
                ('Sextupole', (0.537, 0.745, 0.525)),
                ('Octupole', (0.5, 0.5, 0.0)),
                ('Solenoid', (1.0, 138.0 / 255.0, 0.0)),
                ('RFCavity', (1.0, 1.0, 0.0)),
                ('TravelingWave', (0.0, 0.6, 0.0)),
                ('Drift', (0.0, 0.0, 1.0)),
                ('ScalingFFA', (0.0, 0.65, 0.65)),
                ('Probe', (0.65, 0.65, 0.65)),
            ]
            present = []
            for label, color in legend:
                color_arr = np.asarray(color, dtype=float)
                if np.any(np.all(np.isclose(unique_colors, color_arr, atol=5e-3), axis=1)):
                    present.append((label, color))
            if present:
                plotter.add_legend(present, bcolor=(1.0, 1.0, 1.0), face='circle', border=True, size=(0.2, 0.24))
    plotter.add_mesh(mesh, **add_mesh_kwargs)
    plotter.add_axes()
    plotter.show_grid()
    plotter.show()
    return 0

def dot(a, b):
    return sum(a[i]*b[i] for i in range(len(a)))

def normalize(a):
    length = math.sqrt(dot(a, a))
    for i in range(3):
        a[i]/=length
    return a

def distance(a, b):
    c = [0] * 2
    for i in range(len(a)):
        c[i] = a[i] - b[i]
    return math.sqrt(dot(c, c))

def cross(a, b):
    c = [0, 0, 0]
    c[0] = a[1]*b[2] - a[2]*b[1]
    c[1] = a[2]*b[0] - a[0]*b[2]
    c[2] = a[0]*b[1] - a[1]*b[0]
    return c

class Quaternion:
    def __init__(self, values):
        self.R = values

    def __str__(self):
        return str(self.R)

    def __mul__(self, other):
        imagThis = self.imag()
        imagOther = other.imag()
        cro = cross(imagThis, imagOther)

        ret = ([self.R[0] * other.R[0] - dot(imagThis, imagOther)] +
               [self.R[0] * imagOther[0] + other.R[0] * imagThis[0] + cro[0],
                self.R[0] * imagOther[1] + other.R[0] * imagThis[1] + cro[1],
                self.R[0] * imagOther[2] + other.R[0] * imagThis[2] + cro[2]])

        return Quaternion(ret)

    def imag(self):
        return self.R[1:]

    def conjugate(self):
        ret = [0] * 4
        ret[0] = self.R[0]
        ret[1] = -self.R[1]
        ret[2] = -self.R[2]
        ret[3] = -self.R[3]

        return Quaternion(ret)

    def inverse(self):
        return self.conjugate()

    def rotate(self, vec3D):
        quat = Quaternion([0.0] + vec3D)
        conj = self.conjugate()

        ret = self * (quat * conj)
        return ret.R[1:]

def getQuaternion(u, ref):
    u = normalize(u)
    ref = normalize(ref)
    axis = cross(u, ref)
    normAxis = math.sqrt(dot(axis, axis))

    if normAxis < 1e-12:
        if math.fabs(dot(u, ref) - 1.0) < 1e-12:
            return Quaternion([1.0, 0.0, 0.0, 0.0])

        return Quaternion([0.0, 1.0, 0.0, 0.0])

    axis = normalize(axis)
    cosAngle = math.sqrt(0.5 * (1 + dot(u, ref)))
    sinAngle = math.sqrt(1 - cosAngle * cosAngle)

    return Quaternion([cosAngle, sinAngle * axis[0], sinAngle * axis[1], sinAngle * axis[2]])

def exportVTK():
    vertices_str = ""
    triangles_str = ""
    color_str = ""
    cellTypes_str = ""
    startIdx = 0
    vertexCounter = 0
    cellCounter = 0
    lookup_table = []
    lookup_table.append([0.5, 0.5, 0.5, 0.5])
    lookup_table.append([1.0, 0.847, 0.0, 1.0])
    lookup_table.append([1.0, 0.0, 0.0, 1.0])
    lookup_table.append([0.537, 0.745, 0.525, 1.0])
    lookup_table.append([0.5, 0.5, 0.0, 1.0])
    lookup_table.append([1.0, 0.5411764706, 0.0, 1.0])
    lookup_table.append([1.0, 1.0, 0.0, 1.0])
    lookup_table.append([0.0, 0.6, 0.0, 1.0])
    lookup_table.append([0.0, 0.0, 1.0, 1.0])
    lookup_table.append([0.0, 0.65, 0.65, 1.0])
    lookup_table.append([0.65, 0.65, 0.65, 0.3])

    decodeVertices()

    for i in range(len(vertices)):
        for j in range(0, len(vertices[i]), 3):
            vertices_str += ("%f %f %f\n" %(vertices[i][j], vertices[i][j+1], vertices[i][j+2]))
            vertexCounter += 1

        for j in range(0, len(triangles[i]), 3):
            triangles_str += ("3 %d %d %d\n" % (triangles[i][j] + startIdx, triangles[i][j+1] + startIdx, triangles[i][j+2] + startIdx))
            cellTypes_str += "5\n"
            tmp_color = lookup_table[color[i]]
            color_str += ("%f %f %f %f\n" % (tmp_color[0], tmp_color[1], tmp_color[2], tmp_color[3]))
            cellCounter += 1
        if not triangles[i]:
            for j in range(1, len(vertices[i]) // 3):
                triangles_str += '2 %d %d\n' % (startIdx+j-1, startIdx+j)
                cellTypes_str += '3\n'
                color_str += '0.5 0.5 0.5 1\n'
                cellCounter += 1
        startIdx = vertexCounter

    fh = open('single_particle_ElementPositions.vtk','w')
    fh.write("# vtk DataFile Version 2.0\n")
    fh.write("test\nASCII\n\n")
    fh.write("DATASET UNSTRUCTURED_GRID\n")
    fh.write("POINTS " + str(vertexCounter) + " float\n")
    fh.write(vertices_str)
    fh.write("CELLS " + str(cellCounter) + " " + str(sum(len(line.split()) for line in triangles_str.splitlines())) + "\n")
    fh.write(triangles_str)
    fh.write("CELL_TYPES " + str(cellCounter) + "\n")
    fh.write(cellTypes_str)
    fh.write("CELL_DATA " + str(cellCounter) + "\n")
    fh.write("COLOR_SCALARS type 4\n")
    fh.write(color_str + "\n")
    fh.close()

def getNormal(tri_vertices):
    vec1 = [tri_vertices[1][0] - tri_vertices[0][0],
            tri_vertices[1][1] - tri_vertices[0][1],
            tri_vertices[1][2] - tri_vertices[0][2]]
    vec2 = [tri_vertices[2][0] - tri_vertices[0][0],
            tri_vertices[2][1] - tri_vertices[0][1],
            tri_vertices[2][2] - tri_vertices[0][2]]
    return normalize(cross(vec1,vec2))

def exportWeb(bgcolor):
    lookup_table = []
    lookup_table.append([0.5, 0.5, 0.5])
    lookup_table.append([1.0, 0.847, 0.0])
    lookup_table.append([1.0, 0.0, 0.0])
    lookup_table.append([0.537, 0.745, 0.525])
    lookup_table.append([0.5, 0.5, 0.0])
    lookup_table.append([1.0, 0.5411764706, 0.0])
    lookup_table.append([1.0, 1.0, 0.0])
    lookup_table.append([0.0, 0.6, 0.0])
    lookup_table.append([0.0, 0.0, 1.0])
    lookup_table.append([0.0, 0.65, 0.65])
    lookup_table.append([0.65, 0.65, 0.65])

    decodeVertices()

    mesh = "'data:"
    mesh += "{"
    mesh += "\"autoClear\":true,"
    mesh += "\"clearColor\":[0.0000,0.0000,0.0000],"
    mesh += "\"ambientColor\":[0.0000,0.0000,0.0000],"
    mesh += "\"gravity\":[0.0000,-9.8100,0.0000],"
    mesh += "\"cameras\":["
    mesh += "{"
    mesh += "\"name\":\"Camera\","
    mesh += "\"id\":\"Camera\","
    mesh += "\"position\":[21.7936,2.2312,-85.7292],"
    mesh += "\"rotation\":[0.0432,-0.1766,-0.0668],"
    mesh += "\"fov\":0.8578,"
    mesh += "\"minZ\":10.0000,"
    mesh += "\"maxZ\":10000.0000,"
    mesh += "\"speed\":1.0000,"
    mesh += "\"inertia\":0.9000,"
    mesh += "\"checkCollisions\":false,"
    mesh += "\"applyGravity\":false,"
    mesh += "\"ellipsoid\":[0.2000,0.9000,0.2000]"
    mesh += "}],"
    mesh += "\"activeCamera\":\"Camera\","
    mesh += "\"lights\":["
    mesh += "{"
    mesh += "\"name\":\"Lamp\","
    mesh += "\"id\":\"Lamp\","
    mesh += "\"type\":0.0000,"
    mesh += "\"position\":[4.0762,34.9321,-63.5788],"
    mesh += "\"intensity\":1.0000,"
    mesh += "\"diffuse\":[1.0000,1.0000,1.0000],"
    mesh += "\"specular\":[1.0000,1.0000,1.0000]"
    mesh += "}],"
    mesh += "\"materials\":[],"
    mesh += "\"meshes\":["

    for i in range(len(triangles)):
        vertex_list = []
        indices_list = []
        normals_list = []
        color_list = []
        for j in range(0, len(triangles[i]), 3):
            tri_vertices = []
            idcs = triangles[i][j:j + 3]
            tri_vertices.append(vertices[i][3 * idcs[0]:3 * (idcs[0] + 1)])
            tri_vertices.append(vertices[i][3 * idcs[1]:3 * (idcs[1] + 1)])
            tri_vertices.append(vertices[i][3 * idcs[2]:3 * (idcs[2] + 1)])
            indices_list.append(','.join(str(n) for n in range(len(vertex_list),len(vertex_list) + 3)))
            # left hand order!
            vertex_list.append(','.join("%.5f" % (round(n,5) + 0.0) for n in tri_vertices[0]))
            vertex_list.append(','.join("%.5f" % (round(n,5) + 0.0) for n in tri_vertices[2]))
            vertex_list.append(','.join("%.5f" % (round(n,5) + 0.0) for n in tri_vertices[1]))
            normal = getNormal(tri_vertices)
            normals_list.append(','.join("%.5f" % (round(n,5) + 0.0) for n in normal * 3))
            color_list.append(','.join([str(n) for n in lookup_table[color[i]]] * 3))
        mesh += "{"
        mesh += "\"name\":\"element_" + str(i) + "\","
        mesh += "\"id\":\"element_" + str(i) + "\","
        mesh += "\"position\":[0.0,0.0,0.0],"
        mesh += "\"rotation\":[0.0,0.0,0.0],"
        mesh += "\"scaling\":[1.0,1.0,1.0],"
        mesh += "\"isVisible\":true,"
        mesh += "\"isEnabled\":true,"
        mesh += "\"useFlatShading\":false,"
        mesh += "\"checkCollisions\":false,"
        mesh += "\"billboardMode\":0,"
        mesh += "\"receiveShadows\":false,"
        mesh += "\"positions\":[" + ','.join(vertex_list) + "],"
        mesh += "\"normals\":[" + ','.join(normals_list) + "],"
        mesh += "\"indices\":[" + ','.join(indices_list) + "],"
        mesh += "\"colors\":[" + ','.join(color_list) + "],"
        mesh += "\"subMeshes\":["
        mesh += "{"
        mesh += "\"materialIndex\":0,"
        mesh += " \"verticesStart\":0,"
        mesh += " \"verticesCount\":" + str(len(triangles[i])) + ","
        mesh += " \"indexStart\":0,"
        mesh += " \"indexCount\":" + str(len(triangles[i])) + ""
        mesh += "}]"
        mesh += "}"
        mesh += ","

        del normals_list[:]
        del vertex_list[:]
        del color_list[:]
        del indices_list[:]

    mesh = mesh[:-1] + "]"
    mesh += "}'"
    index_compressed = base64.b64decode(index_base64)
    index = zlib.decompress(index_compressed).decode('utf-8')
    if (len(bgcolor) == 3):
        mesh += ";\n            "
        mesh += "scene.clearColor = new BABYLON.Color3(%f, %f, %f)" % (bgcolor[0], bgcolor[1], bgcolor[2])

    index = index.replace('##DATA##', mesh)
    fh = open('single_particle_ElementPositions.html','w')
    fh.write(index)
    fh.close()

def computeMinAngle(idx, curAngle, positions, connections, check):
    matrix = [[-math.cos(curAngle), -math.sin(curAngle)], [math.sin(curAngle), -math.cos(curAngle)]]

    minAngle = 2 * math.pi
    nextIdx = -1

    for j in connections[idx]:
        direction = [positions[j][0] - positions[idx][0],
                     positions[j][1] - positions[idx][1]]
        direction = [dot(matrix[0],direction), dot(matrix[1],direction)]

        if math.fabs(dot([1.0, 0.0], direction) / distance(positions[j], positions[idx]) - 1.0) < 1e-6: continue

        angle = math.fmod(math.atan2(direction[1],direction[0]) + 2 * math.pi, 2 * math.pi)

        if angle < minAngle:
            nextIdx = j
            minAngle = angle
        if angle == minAngle and check:
            dire =  [positions[j][0] - positions[idx][0],
                     positions[j][1] - positions[idx][1]]
            minA0 = math.atan2(dire[1], dire[0])
            minA1 = computeMinAngle(nextIdx, minA0, positions, connections, False)
            minA2 = computeMinAngle(j, minA0, positions, connections, False)
            if minA2[1] < minA2[1]:
                nextIdx = j

    if nextIdx == -1:
        nextIdx = connections[idx][0]

    return (nextIdx, minAngle)

def squashVertices(positionDict, connections):
    removedItems = []
    indices = [int(k) for k in positionDict.keys()]
    idxChanges = indices
    for i in indices:
        if i in removedItems:
            continue
        for j in indices:
            if j in removedItems or j == i:
                continue

            if distance(positionDict[i], positionDict[j]) < 1e-6:
                connections[j] = list(set(connections[j]))
                if i in connections[j]:
                    connections[j].remove(i)
                if j in connections[i]:
                    connections[i].remove(j)

                connections[i].extend(connections[j])
                connections[i] = list(set(connections[i]))
                connections[i].sort()

                for k in connections.keys():
                    if k == i: continue
                    if j in connections[k]:
                        idx = connections[k].index(j)
                        connections[k][idx] = i

                idxChanges[j] = i
                removedItems.append(j)

    for i in removedItems:
        del positionDict[i]
        del connections[i]

    for i in connections.keys():
        connections[i] = list(set(connections[i]))
        connections[i].sort()

    return idxChanges

def computeLineEquations(positions, connections):
    cons = set()
    for i in connections.keys():
        for j in connections[i]:
            cons.add((min(i, j), max(i, j)))

    lineEquations = {}
    for item in cons:
        a = (positions[item[1]][1] - positions[item[0]][1])
        b = -(positions[item[1]][0] - positions[item[0]][0])

        xm = 0.5 * (positions[item[0]][0] + positions[item[1]][0])
        ym = 0.5 * (positions[item[0]][1] + positions[item[1]][1])
        c = -(a * xm +  b * ym)

        lineEquations[item] = (a, b, c)

    return lineEquations

def checkPossibleSegmentIntersection(segment, positions, lineEquations, minAngle, lastIntersection):
    item1 = (min(segment), max(segment))

    (a1, b1, c1) = (0,0,0)
    A = [0]*2
    B = A

    if segment[0] == None:
        A = lastIntersection
        B = positions[segment[1]]

        a1 = B[1] - A[1]
        b1 = -(B[0] - A[0])
        xm = 0.5 * (A[0] + B[0])
        ym = 0.5 * (A[1] + B[1])
        c1 = -(a1 * xm + b1 * ym)

    else:
        A = positions[segment[0]]
        B = positions[segment[1]]

        (a1, b1, c1) = lineEquations[item1]

        if segment[1] < segment[0]:
            (a1, b1, c1) = (-a1, -b1, -c1)

    curAngle = math.atan2(a1, -b1)
    matrix = [[-math.cos(curAngle), -math.sin(curAngle)], [math.sin(curAngle), -math.cos(curAngle)]]

    origMinAngle = minAngle

    segment1 = [B[0] - A[0], B[1] - A[1], 0.0]

    intersectingSegments = []
    distanceAB = distance(A, B)
    for item2 in lineEquations.keys():
        item = item2
        C = positions[item[0]]
        D = positions[item[1]]

        if segment[0] == None:
            if (segment[1] == item[0] or
                segment[1] == item[1]): continue
        else:
            if (item1[0] == item[0] or
                item1[1] == item[0] or
                item1[0] == item[1] or
                item1[1] == item[1]): continue

        nodes = set([item1[0],item1[1],item[0],item[1]])
        if len(nodes) < 4: continue       # share same vertex

        (a2, b2, c2) = lineEquations[item]

        segment2 = [C[0] - A[0], C[1] - A[1], 0.0]
        segment3 = [D[0] - A[0], D[1] - A[1], 0.0]

        # check that C and D aren't on the same side of AB
        if cross(segment1, segment2)[2] * cross(segment1, segment3)[2] > 0.0: continue

        if cross(segment1, segment2)[2] < 0.0 or cross(segment1, segment3)[2] > 0.0:
            (C, D, a2, b2, c2) = (D, C, -a2, -b2, -c2)
            item = (item[1], item[0])

        denominator = a1 * b2 - b1 * a2
        if math.fabs(denominator) < 1e-9: continue

        px = (b1 * c2 - b2 * c1) / denominator
        py = (a2 * c1 - a1 * c2) / denominator

        distanceCD = distance(C, D)

        distanceAP = distance(A, [px, py])
        distanceBP = distance(B, [px, py])
        distanceCP = distance(C, [px, py])
        distanceDP = distance(D, [px, py])

        # check intersection is between AB and CD
        check1 = (distanceAP - 1e-6 < distanceAB and distanceBP - 1e-6 < distanceAB)
        check2 = (distanceCP - 1e-6 < distanceCD and distanceDP - 1e-6 < distanceCD)
        if not check1 or not check2: continue

        if math.fabs(dot(segment1, [D[0] - C[0], D[1] - C[1], 0.0]) / (distanceAB * distanceCD) + 1.0) < 1e-9: continue

        if ((distanceAP < 1e-6) or
            (distanceBP < 1e-6 and distanceCP < 1e-6) or
            (distanceDP < 1e-6)):
            continue

        direction = [D[0] - C[0], D[1] - C[1]]
        direction = [dot(matrix[0], direction), dot(matrix[1], direction)]
        angle = math.fmod(math.atan2(direction[1], direction[0]) + 2 * math.pi, 2 * math.pi)

        newSegment = ([px, py], item[1], distanceAP, angle)

        if distanceCP < 1e-6 and angle > origMinAngle: continue
        if distanceBP > 1e-6 and angle > math.pi: continue

        if len(intersectingSegments) == 0:
            intersectingSegments.append(newSegment)
            minAngle = angle
        else:
            if intersectingSegments[0][2] - 1e-9 > distanceAP:
                intersectingSegments[0] = newSegment
                minAngle = angle
            elif intersectingSegments[0][2] + 1e-9 > distanceAP and angle < minAngle:
                intersectingSegments[0] = newSegment
                minAngle = angle

    return intersectingSegments

def projectToPlane(normal):
    fh = open('single_particle_ElementPositions.gpl','w')
    normal = normalize(normal)
    ori = getQuaternion(normal, [0, 0, 1])

    left2Right = [0, 0, 1]
    if math.fabs(math.fabs(dot(normal, left2Right)) - 1) < 1e-9:
        left2Right = [1, 0, 0]
    rotL2R = ori.rotate(left2Right)
    deviation = math.atan2(rotL2R[1], rotL2R[0])
    rotBack = Quaternion([math.cos(0.5 * deviation), 0, 0, -math.sin(0.5 * deviation)])
    ori = rotBack * ori

    decodeVertices()

    for i in range(len(vertices)):
        positions = {}
        connections = {}
        for j in range(0, len(vertices[i]), 3):
            nextPos3D = ori.rotate(vertices[i][j:j+3])
            nextPos2D = nextPos3D[0:2]
            positions[j/3] = nextPos2D

        if len(positions) == 0:
            continue

        idx = 0
        maxX = positions[0][0]
        for j in positions.keys():
            if positions[j][0] > maxX:
                maxX = positions[j][0]
                idx = j
            if positions[j][0] == maxX and positions[j][1] > positions[idx][1]:
                idx = j

        for j in range(0, len(triangles[i]), 3):
            for k in range(0, 3):
                vertIdx = triangles[i][j + k]
                if not vertIdx in connections:
                    connections[vertIdx] = []
                for l in range(1, 3):
                    connections[vertIdx].append(triangles[i][j + ((k + l) % 3)])

        numConnections = 0
        for j in connections.keys():
            connections[j] = list(set(connections[j]))
            numConnections += len(connections[j])

        numConnections /= 2
        idChanges = squashVertices(positions, connections)

        lineEquations = computeLineEquations(positions, connections)

        idx = idChanges[int(idx)]
        fh.write("%.6f    %.6f\n" % (positions[idx][0], positions[idx][1]))

        curAngle = math.pi
        origin = idx
        count = 0
        passed = []
        while (count == 0 or distance(positions[origin], positions[idx]) > 1e-9) and not count > numConnections:
            nextGen = computeMinAngle(idx, curAngle, positions, connections, False)
            nextIdx = nextGen[0]
            direction = [positions[nextIdx][0] - positions[idx][0],
                         positions[nextIdx][1] - positions[idx][1]]
            curAngle = math.atan2(direction[1], direction[0])

            intersections = checkPossibleSegmentIntersection((idx, nextIdx), positions, lineEquations, nextGen[1], [])
            if len(intersections) > 0:
                while len(intersections) > 0 and not count > numConnections:
                    fh.write("%.6f    %.6f\n" %(intersections[0][0][0], intersections[0][0][1]))
                    count += 1
    
                    idx = intersections[0][1]
                    direction = [positions[idx][0] - intersections[0][0][0],
                                 positions[idx][1] - intersections[0][0][1]]
                    curAngle = math.atan2(direction[1], direction[0])
                    nextGen = computeMinAngle(idx, curAngle, positions, connections, False)
    
                    intersections = checkPossibleSegmentIntersection((None, idx), positions, lineEquations, nextGen[1], intersections[0][0])
            else:
                idx = nextIdx
    
            fh.write("%.6f    %.6f\n" % (positions[idx][0], positions[idx][1]))
    
            if idx in passed:
                direction1 = [positions[idx][0] - positions[passed[-1]][0],
                              positions[idx][1] - positions[passed[-1]][1]]
                direction2 = [positions[origin][0] - positions[passed[-1]][0],
                              positions[origin][1] - positions[passed[-1]][1]]
                dist1 = distance(positions[idx], positions[passed[-1]])
                dist2 = distance(positions[origin], positions[passed[-1]])
                if dist1 * dist2 > 0.0 and math.fabs(math.fabs(dot(direction1, direction2) / (dist1 * dist2)) - 1.0) > 1e-9:
                    sys.stderr.write("error: projection cycling on element id: %d, vertex id: %d\n" %(i, idx))
                break

            passed.append(idx)
            count += 1
        fh.write("\n")

        if count > numConnections:
            sys.stderr.write("error: projection cycling on element id: %d\n" % i)

        for j in range(0, len(decoration[i]), 6):
            for k in range(j, j + 6, 3):
                nextPos3D = ori.rotate(decoration[i][k:k+3])
                fh.write("%.6f    %.6f\n" % (nextPos3D[0], nextPos3D[1]))
            fh.write("\n")

    fh.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--export-vtk', action='store_true')
    parser.add_argument('--export-web', action='store_true')
    parser.add_argument('--show', action='store_true')
    parser.add_argument('--background', nargs=3, type=float)
    parser.add_argument('--project-to-plane', action='store_true')
    parser.add_argument('--normal', nargs=3, type=float)
    args = parser.parse_args()

    if (args.export_vtk):
        exportVTK()
        sys.exit()

    if (args.export_web):
        bgcolor = []
        if (args.background):
            validBackground = True
            for comp in bgcolor:
                if comp < 0.0 or comp > 1.0:
                    validBackground = False
                    break
            if (validBackground):
                bgcolor = args.background
        exportWeb(bgcolor)
        sys.exit()

    if (args.show):
        sys.exit(showVTK())

    if (args.project_to_plane):
        normal = [0.0, 1.0, 0.0]
        if (args.normal):
            normal = args.normal
        projectToPlane(normal)
        sys.exit()

    parser.print_help()
