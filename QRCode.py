import MyGalois as mgf
from PIL import Image, ImageDraw

class QRCode:
    def __init__(self, msg: str, ec_level: str):
        self.ec_level = ec_level
        self.msg = msg
        self.mode = get_qr_mode(self.msg)
        self.version = get_qr_version(self.msg, self.ec_level, self.mode)
        self.mask = get_best_mask(self.msg, self.ec_level)
        self.qrcode = qr_generate(self.msg, self.mask, self.ec_level)
        self.ascii = get_qr_ascii(self.qrcode)
    
    def qr_image(self):
        imagem(self.qrcode)

def msg_mask(row, col, qr_msg_ch, n): # Aplica a mascara no caractere específico
    match n:
        case 0:
            return int(qr_msg_ch if ((row + col) % 2 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 1:
            return int(qr_msg_ch if (row % 2 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 2:
            return int(qr_msg_ch if (col % 3 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 3:
            return int(qr_msg_ch if ((row + col) % 3 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 4:
            return int(qr_msg_ch if ((int(row/2) + int(col/3)) % 2 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 5:
            return int(qr_msg_ch if (((row * col) % 2) + ((row * col) % 3) != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 6:
            return int(qr_msg_ch if ((((row * col) % 2) + ((row * col) % 3)) % 2 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))
        case 7:
            return int(qr_msg_ch if ((((row + col) % 2) + ((row * col) % 3)) % 2 != 0) else (1 if (int(qr_msg_ch) == 0) else 0))

def set_code_msg(qrcode, qr_msg, mask_code: int): # Passa colocando a mensagem no QR Code na ordem correta, já utilizando a máscara mask_code
    ch_index=0
    i=len(qrcode)-1
    while(i>0):
        for row in range(len(qrcode)-1,-1,-1):
            for col in range(i,i-2,-1):
                if qrcode[row][col] == 3:
                    qrcode[row][col] = msg_mask(row, col, qr_msg[ch_index], mask_code)
                    ch_index+=1
                    
        else:
            i-=2
            if i == 6:
                i-=1
        for row in range(len(qrcode)):
            for col in range(i,i-2,-1):
                if qrcode[row][col] == 3:
                    qrcode[row][col] = msg_mask(row, col, qr_msg[ch_index], mask_code)
                    ch_index+=1
                    
        else:
            i-=2
            if i == 6:
                i-=1

def get_qr_ascii(qrcode: list) -> str:
    qrcode_ascii = str()
    qrcode_ascii += ''.join(''.join("░" for _ in range(len(qrcode)+8)) + '\n' for _ in range(4))
    for i in range(len(qrcode)):
        qrcode_ascii += "░░░░"
        for j in range(len(qrcode[i])):
            match(qrcode[i][j]):
                case 0:
                    qrcode_ascii += "░"
                case 1:
                    qrcode_ascii += "█"
        qrcode_ascii += "░░░░\n"
    qrcode_ascii += ''.join(''.join("░" for _ in range(len(qrcode)+8)) + '\n' for _ in range(4))
    return qrcode_ascii

def set_finder(qrcode: list):
    qr_size = len(qrcode)
    for i in range(7):
        for j in range(7):
            match i:
                case 0 | 6:
                    qrcode[i][j] = 1
                    qrcode[qr_size-7+i][j] = 1
                    qrcode[i][qr_size-7+j] = 1
                case 1 | 5:
                    if j == 0 or j == 6:
                        qrcode[i][j] = 1
                        qrcode[qr_size-7+i][j] = 1
                        qrcode[i][qr_size-7+j] = 1
                    else:
                        qrcode[i][j] = 0
                        qrcode[qr_size-7+i][j] = 0
                        qrcode[i][qr_size-7+j] = 0
                case 2 | 3 | 4:
                    if j == 1 or j == 5:
                        qrcode[i][j] = 0
                        qrcode[qr_size-7+i][j] = 0
                        qrcode[i][qr_size-7+j] = 0
                    else:
                        qrcode[i][j] = 1
                        qrcode[qr_size-7+i][j] = 1
                        qrcode[i][qr_size-7+j] = 1

def set_separators(qrcode: list):
    qr_size = len(qrcode)
    for j in range(8):
        qrcode[7][j] = 0
        qrcode[7][qr_size-1-j] = 0
        qrcode[qr_size-1-7][j] = 0
        if j == 7:
            for i in range (8):
                qrcode[i][7] = 0
                qrcode[i][qr_size-1-j] = 0
                qrcode[qr_size-1-i][j] = 0

def set_timing_patterns(qrcode: list):
    qr_size = len(qrcode)
    bit = 1
    for i in range(qr_size-8-7):
        qrcode[8+i][6] = bit
        qrcode[6][8+i] = bit
        bit = 1 if bit == 0 else 0

def set_dark_module(qrcode: list):
    qr_size = len(qrcode)
    qrcode[qr_size-8][8] = 1

def ec_level_generator(ec_level: str, qrcode_mask: int) -> str:
    format_string = str()
    ec_level_ch = str()
    match ec_level:
        case 'L':
            ec_level_ch += '01'
        case 'M':
            ec_level_ch += '00'
        case 'Q':
            ec_level_ch += '11'
        case 'H':
            ec_level_ch += '10'
    format_string += (ec_level_ch + f'{qrcode_mask:03b}' + '0000000000').lstrip('0')

    G = '10100110111'
    while len(format_string) >= 11:
        format_string = str_xor(format_string, G.ljust(len(format_string),'0'))
        format_string = format_string.lstrip('0')
    
    format_string = ec_level_ch + f'{qrcode_mask:03b}' + format_string.rjust(10,'0')
    format_string = str_xor(format_string, '101010000010010')
    return format_string

def str_xor(str1: str, str2: str) -> str:
    xor = str()
    max_len = max(len(str1), len(str2))
    str1 = str1.zfill(max_len)
    str2 = str2.zfill(max_len)
    for i in range(max_len):
        xor += str(int(str1[i]) ^ int(str2[i]))
    return xor

def set_ec_level(qrcode: list, ec_level_ch: str, mask_code: int):# Colocando o nível de correção de erro do QR Code
    ec_level = ec_level_generator(ec_level_ch, mask_code)
    qr_size = len(qrcode)-1
    ch_index = 0
    for i in range(7):
        qrcode[qr_size-i][8] = int(ec_level[ch_index])
        if i < 6:
            qrcode[8][i] = int(ec_level[ch_index])
        else:
            qrcode[8][i+1] = int(ec_level[ch_index])
        ch_index += 1
    for i in range(8):
        qrcode[8][qr_size-7+i] = int(ec_level[ch_index])
        if i < 2:
            qrcode[8-i][8] = int(ec_level[ch_index])
        else:
            qrcode[8-i-1][8] = int(ec_level[ch_index])
        ch_index += 1

def ecc_func_geradora_gen(n: int, GF: mgf.GF) -> list:
    for i in range(1,n):
        if i == 1:
            a = mgf.log_list([0,0], GF)

        b = mgf.log_list([0,i], GF)
        a = mgf.poly_multiplication(a, b, GF)
    return a

def set_alignment_patterns(qrcode: list, version: int):
    if version < 2:
        return
    
    alingment_pattern_locs = {1: [6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6], 2: [18, 22, 26, 30, 34, 22, 24, 26, 28, 30, 32, 34, 26, 26, 26, 30, 30, 30, 34, 28, 26, 30, 28, 32, 30, 34, 26, 30, 26, 30, 34, 30, 34, 30, 24, 28, 32, 26, 30], 3: [0, 0, 0, 0, 0, 38, 42, 46, 50, 54, 58, 62, 46, 48, 50, 54, 56, 58, 62, 50, 50, 54, 54, 58, 58, 62, 50, 54, 52, 56, 60, 58, 62, 54, 50, 54, 58, 54, 58], 4: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 66, 70, 74, 78, 82, 86, 90, 72, 74, 78, 80, 84, 86, 90, 74, 78, 78, 82, 86, 86, 90, 78, 76, 80, 84, 82, 86], 5: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 94, 98, 102, 106, 110, 114, 118, 98, 102, 104, 108, 112, 114, 118, 102, 102, 106, 110, 110, 114], 6: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 122, 126, 130, 134, 138, 142, 146, 126, 128, 132, 136, 138, 142], 7: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 150, 154, 158, 162, 166, 170]}
    qr_size = len(qrcode)-1
    for i in range(1,8):
        for j in range(1,8):
            row = alingment_pattern_locs[i][version-2]
            col = alingment_pattern_locs[j][version-2]

            if row == 0 or col == 0:
                continue
            elif row == 6 and (col == 6 or col == qr_size - 6):
                continue
            elif col == 6 and row == qr_size - 6:
                continue
            for k_i in range(5):
                match k_i:
                    case 0 | 4:
                        qrcode[row-2+k_i][col-2] = 1
                        qrcode[row-2+k_i][col-1] = 1
                        qrcode[row-2+k_i][col+0] = 1
                        qrcode[row-2+k_i][col+1] = 1
                        qrcode[row-2+k_i][col+2] = 1
                    case 1 | 3:
                        qrcode[row-2+k_i][col-2] = 1
                        qrcode[row-2+k_i][col-1] = 0
                        qrcode[row-2+k_i][col+0] = 0
                        qrcode[row-2+k_i][col+1] = 0
                        qrcode[row-2+k_i][col+2] = 1
                    case 2:
                        qrcode[row-2+k_i][col-2] = 1
                        qrcode[row-2+k_i][col-1] = 0
                        qrcode[row-2+k_i][col+0] = 1
                        qrcode[row-2+k_i][col+1] = 0
                        qrcode[row-2+k_i][col+2] = 1

def version_pattern_gen(version: int) -> str:
    version_pattern = str()
    version_pattern = (f'{version:06b}' + '000000000000').lstrip('0')

    G = '1111100100101'
    while len(version_pattern) > 12:
        version_pattern = str_xor(version_pattern, G.ljust(len(version_pattern),'0'))
        version_pattern = version_pattern.lstrip('0')
    
    version_pattern = f'{version:06b}' + version_pattern.rjust(12,'0')
    return version_pattern

def set_version_pattern(qrcode: list, version: int):
    if version < 7:
        return
    version_pattern = version_pattern_gen(version)
    qr_size = len(qrcode) - 1
    ch_index = 0
    for i in range(6):
        for j in range(3):
            qrcode[qr_size-8-j][5-i] = int(version_pattern[ch_index])
            qrcode[5-i][qr_size-8-j] = int(version_pattern[ch_index])
            ch_index += 1

def str_to_bin(text: str, mode: str) -> str:
    bin_text = str()
    if mode == '0100':
        bin_text = ''.join(format(ord(text[i]), '08b') for i in range(len(text)))
    if mode == '0001':
        dummy_list = list()
        if len(str(text)) % 3 == 0:
            dummy_list = list(str(text)[i*3:i*3+3] for i in range(int(len(str(text))/3)))
        else:
            dummy_list = list(str(text)[i*3:i*3+3] for i in range(int(len(str(text))/3)+1))

        for i in range(len(dummy_list)):
            if len(dummy_list[i].lstrip('0')) == 3:
                dummy_list[i] = ''.join(format(int(dummy_list[i]), '010b'))
            elif len(dummy_list[i].lstrip('0')) == 2:
                dummy_list[i] = ''.join(format(int(dummy_list[i]), '07b'))
            else:
                dummy_list[i] = ''.join(format(int(dummy_list[i]), '04b'))
        bin_text = ''.join(dummy_list[i] for i in range(len(dummy_list)))
    elif mode == '0010':
        alphanumeric_list = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', ' ', '$', '%', '*', '+', '-', '.', '/', ':']
        dummy_list = list()
        if len(text) % 2 == 0:
            dummy_list = list(text[i*2:i*2+2] for i in range(int(len(text)/2)))
        else:
            dummy_list = list(text[i*2:i*2+2] for i in range(int(len(text)/2)+1))

        for i in range(len(dummy_list)):
            if len(dummy_list[i]) == 2:
                dummy_list[i] = ''.join(format(((alphanumeric_list.index(dummy_list[i][0])) * 45 + (alphanumeric_list.index(dummy_list[i][1]))), '011b'))
            else:
                dummy_list[i] = ''.join(format(alphanumeric_list.index(dummy_list[i]), '06b'))
        bin_text = ''.join(dummy_list[i] for i in range(len(dummy_list)))
    elif mode == '1000':
        dummy_list = list()
        for jp_ch in text:
            jp_ch_hex = int(jp_ch.encode('shift_jis').hex(), 16)
            if jp_ch_hex >= 0x8140 and jp_ch_hex <= 0x9ffc:
                jp_ch_hex = jp_ch_hex - 0x8140
                jp_ch_hex_str = str(bin(jp_ch_hex))[2::]
                jp_ch_hex_str = jp_ch_hex_str.rjust(16,'0')
                jp_ch_hex = int(jp_ch_hex_str[0:8],2) * 0xc0 + int(jp_ch_hex_str[8::], 2)
            elif jp_ch_hex >= 0xe040 and jp_ch_hex <= 0xebbf:
                jp_ch_hex = jp_ch_hex - 0xc140
                jp_ch_hex_str = str(bin(jp_ch_hex))[2::]
                jp_ch_hex_str = jp_ch_hex_str.rjust(16,'0')
                jp_ch_hex = int(jp_ch_hex_str[0:8],2) * 0xc0 + int(jp_ch_hex_str[8::], 2)
            dummy_list.append(jp_ch_hex)
        bin_text = ''.join(format(dummy_list[i], '013b') for i in range(len(dummy_list)))
    return bin_text

def qr_str_size_text(text: str, version: int, mode: str) -> str:
    size: str
    if version < 10:
        match mode:
            case '0001':
                size = ''.join(format(len(text),"010b")) # Pega o tamanho da mensagem transformado em 10 bits
            case '0010':
                size = ''.join(format(len(text),"09b")) # Pega o tamanho da mensagem transformado em 9 bits
            case '0100':
                size = ''.join(format(len(text),"08b")) # Pega o tamanho da mensagem transformado em 8 bits
            case '1000':
                size = ''.join(format(len(text),"08b")) # Pega o tamanho da mensagem transformado em 8 bits
    elif version < 27:
        match mode:
            case '0001':
                size = ''.join(format(len(text),"012b")) # Pega o tamanho da mensagem transformado em 12 bits
            case '0010':
                size = ''.join(format(len(text),"011b")) # Pega o tamanho da mensagem transformado em 11 bits
            case '0100':
                size = ''.join(format(len(text),"016b")) # Pega o tamanho da mensagem transformado em 16 bits
            case '1000':
                size = ''.join(format(len(text),"010b")) # Pega o tamanho da mensagem transformado em 10 bits
    else:
        match mode:
            case '0001':
                size = ''.join(format(len(text),"014b")) # Pega o tamanho da mensagem transformado em 14 bits
            case '0010':
                size = ''.join(format(len(text),"013b")) # Pega o tamanho da mensagem transformado em 13 bits
            case '0100':
                size = ''.join(format(len(text),"016b")) # Pega o tamanho da mensagem transformado em 16 bits
            case '1000':
                size = ''.join(format(len(text),"012b")) # Pega o tamanho da mensagem transformado em 12 bits
    return size

def qr_msg_treatment(msg: str, ec_level: str, version: int, mode: str):
    if mode == '0100':
        max_size = {'L': [17, 32, 53, 78, 106, 134, 154, 192, 230, 271, 321, 367, 425, 458, 520, 586, 644, 718, 792, 858, 929, 1003, 1091, 1171, 1273, 1367, 1465, 1528, 1628, 1732, 1840, 1952, 2068, 2188, 2303, 2431, 2563, 2699, 2809, 2953], 'M': [14, 26, 42, 62, 84, 106, 122, 152, 180, 213, 251, 287, 331, 362, 412, 450, 504, 560, 624, 666, 711, 779, 857, 911, 997, 1059, 1125, 1190, 1264, 1370, 1452, 1538, 1628, 1722, 1809, 1911, 1989, 2099, 2213, 2331], 'Q': [11, 20, 32, 46, 60, 74, 86, 108, 130, 151, 177, 203, 241, 258, 292, 322, 364, 394, 442, 482, 509, 565, 611, 661, 715, 751, 805, 868, 908, 982, 1030, 1112, 1168, 1228, 1283, 1351, 1423, 1499, 1579, 1663], 'H': [7, 14, 24, 34, 44, 58, 64, 84, 98, 119, 137, 155, 177, 194, 220, 250, 280, 310, 338, 382, 403, 439, 461, 511, 535, 593, 625, 658, 698, 742, 790, 842, 898, 958, 983, 1051, 1093, 1139, 1219, 1273]}
    elif mode == '0001':
        max_size = {'L': [41, 77, 127, 187, 255, 322, 370, 461, 552, 652, 772, 883, 1022, 1101, 1250, 1408, 1548, 1725, 1903, 2061, 2232, 2409, 2620, 2812, 3057, 3283, 3517, 3669, 3909, 4158, 4417, 4686, 4965, 5253, 5529, 5836, 6153, 6479, 6743, 7089], 'M': [34, 63, 101, 149, 202, 255, 293, 365, 432, 513, 604, 691, 796, 871, 991, 1082, 1212, 1346, 1500, 1600, 1708, 1872, 2059, 2188, 2395, 2544, 2701, 2857, 3035, 3289, 3486, 3693, 3909, 4134, 4343, 4588, 4775, 5039, 5313, 5596], 'Q': [27, 48, 77, 111, 144, 178, 207, 259, 312, 364, 427, 489, 580, 621, 703, 775, 876, 948, 1063, 1159, 1224, 1358, 1468, 1588, 1718, 1804, 1933, 2085, 2181, 2358, 2473, 2670, 2805, 2949, 3081, 3244, 3417, 3599, 3791, 3993], 'H': [17, 34, 58, 82, 106, 139, 154, 202, 235, 288, 331, 374, 427, 468, 530, 602, 674, 746, 813, 919, 969, 1056, 1108, 1228, 1286, 1425, 1501, 1581, 1677, 1782, 1897, 2022, 2157, 2301, 2361, 2524, 2625, 2735, 2927, 3057]}
    elif mode == '0010':
        max_size = {'L': [25, 47, 77, 114, 154, 195, 224, 279, 335, 395, 468, 535, 619, 667, 758, 854, 938, 1046, 1153, 1249, 1352, 1460, 1588, 1704, 1853, 1990, 2132, 2223, 2369, 2520, 2677, 2840, 3009, 3183, 3351, 3537, 3729, 3927, 4087, 4296], 'M': [20, 38, 61, 90, 122, 154, 178, 221, 262, 311, 366, 419, 483, 528, 600, 656, 734, 816, 909, 970, 1035, 1134, 1248, 1326, 1451, 1542, 1637, 1732, 1839, 1994, 2113, 2238, 2369, 2506, 2632, 2780, 2894, 3054, 3220, 3391], 'Q': [16, 29, 47, 67, 87, 108, 125, 157, 189, 221, 259, 296, 352, 376, 426, 470, 531, 574, 644, 702, 742, 823, 890, 963, 1041, 1094, 1172, 1263, 1322, 1429, 1499, 1618, 1700, 1787, 1867, 1966, 2071, 2181, 2298, 2420], 'H': [10, 20, 35, 50, 64, 84, 93, 122, 143, 174, 200, 227, 259, 283, 321, 365, 408, 452, 493, 557, 587, 640, 672, 744, 779, 864, 910, 958, 1016, 1080, 1150, 1226, 1307, 1394, 1431, 1530, 1591, 1658, 1774, 1852]}
    elif mode == '1000':
        max_size = {'L': [10, 20, 32, 48, 65, 82, 95, 118, 141, 167, 198, 226, 262, 282, 320, 361, 397, 442, 488, 528, 572, 618, 672, 721, 784, 842, 902, 940, 1002, 1066, 1132, 1201, 1273, 1347, 1417, 1496, 1577, 1661, 1729, 1817], 'M': [8, 16, 26, 38, 52, 65, 75, 93, 111, 131, 155, 177, 204, 223, 254, 277, 310, 345, 384, 410, 438, 480, 528, 561, 614, 652, 692, 732, 778, 843, 894, 947, 1002, 1060, 1113, 1176, 1224, 1292, 1362, 1435], 'Q': [7, 12, 20, 28, 37, 45, 53, 66, 80, 93, 109, 125, 149, 159, 180, 198, 224, 243, 272, 297, 314, 348, 376, 407, 440, 462, 496, 534, 559, 604, 634, 684, 719, 756, 790, 832, 876, 923, 972, 1024], 'H': [4, 8, 15, 21, 27, 36, 39, 52, 60, 74, 85, 96, 109, 120, 136, 154, 173, 191, 208, 235, 248, 270, 284, 315, 330, 365, 385, 405, 430, 457, 486, 518, 553, 590, 605, 647, 673, 701, 750, 784]}
    msg_dummy = str(msg)
    if len(msg_dummy) >= max_size[ec_level][version-1]:
        msg_dummy = msg_dummy[0:max_size[ec_level][version-1]]
    return msg_dummy

def get_groups_codewords(codewords: list, ec_level: str, version: int):
    codeblocks_number_g1 = {'L': [1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 4, 2, 4, 3, 5, 5, 1, 5, 3, 3, 4, 2, 4, 6, 8, 10, 8, 3, 7, 5, 13, 17, 17, 13, 12, 6, 17, 4, 20, 19], 'M': [1, 1, 1, 2, 2, 4, 4, 2, 3, 4, 1, 6, 8, 4, 5, 7, 10, 9, 3, 3, 17, 17, 4, 6, 8, 19, 22, 3, 21, 19, 2, 10, 14, 14, 12, 6, 29, 13, 40, 18], 'Q': [1, 1, 2, 2, 2, 4, 2, 4, 4, 6, 4, 4, 8, 11, 5, 15, 1, 17, 17, 15, 17, 7, 11, 11, 7, 28, 8, 4, 1, 15, 42, 10, 29, 44, 39, 46, 49, 48, 43, 34], 'H': [1, 1, 2, 4, 2, 4, 4, 4, 4, 6, 3, 7, 12, 11, 11, 3, 2, 2, 9, 15, 19, 34, 16, 30, 22, 33, 12, 11, 19, 23, 23, 19, 11, 59, 22, 2, 24, 42, 10, 20]}
    codeblocks_in_g1 = {'L': [19, 34, 55, 80, 108, 68, 78, 97, 116, 68, 81, 92, 107, 115, 87, 98, 107, 120, 113, 107, 116, 111, 121, 117, 106, 114, 122, 117, 116, 115, 115, 115, 115, 115, 121, 121, 122, 122, 117, 118], 'M': [16, 28, 44, 32, 43, 27, 31, 38, 36, 43, 50, 36, 37, 40, 41, 45, 46, 43, 44, 41, 42, 46, 47, 45, 47, 46, 45, 45, 45, 47, 46, 46, 46, 46, 47, 47, 46, 46, 47, 47], 'Q': [13, 22, 17, 24, 15, 19, 14, 18, 16, 19, 22, 20, 20, 16, 24, 19, 22, 22, 21, 24, 22, 24, 24, 24, 24, 22, 23, 24, 23, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24], 'H': [9, 16, 13, 9, 11, 15, 13, 14, 12, 15, 12, 14, 11, 12, 12, 15, 14, 14, 13, 15, 16, 13, 15, 16, 15, 16, 15, 15, 15, 15, 15, 15, 15, 16, 15, 15, 15, 15, 15, 15]}
    cw_index = 0
    groups = list()
    for i in range(codeblocks_number_g1[ec_level][version-1]):
        block = list()
        for _ in range(codeblocks_in_g1[ec_level][version-1]):
            block.append(codewords[cw_index])
            cw_index +=1
        groups.append(block)
    if cw_index == len(codewords):
        return groups
    
    codeblocks_number_g2 = {'L': [0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 2, 0, 1, 1, 1, 5, 1, 4, 5, 4, 7, 5, 4, 4, 2, 4, 10, 7, 10, 3, 0, 1, 6, 7, 14, 4, 18, 4, 6], 'M': [0, 0, 0, 0, 0, 0, 0, 2, 2, 1, 4, 2, 1, 5, 5, 3, 1, 4, 11, 13, 0, 0, 14, 14, 13, 4, 3, 23, 7, 10, 29, 23, 21, 23, 26, 34, 14, 32, 7, 31], 'Q': [0, 0, 0, 0, 2, 0, 4, 2, 4, 2, 4, 6, 4, 5, 7, 2, 15, 1, 4, 5, 6, 16, 14, 16, 22, 6, 26, 31, 37, 25, 1, 35, 19, 7, 14, 10, 10, 14, 22, 34], 'H': [0, 0, 0, 0, 2, 0, 1, 2, 4, 2, 8, 4, 4, 5, 7, 13, 17, 19, 16, 10, 6, 0, 14, 2, 13, 4, 28, 31, 26, 25, 28, 35, 46, 1, 41, 64, 46, 32, 67, 61]}
    codeblocks_in_g2 = {'L': [0, 0, 0, 0, 0, 0, 0, 0, 0, 69, 0, 93, 0, 116, 88, 99, 108, 121, 114, 108, 117, 112, 122, 118, 107, 115, 123, 118, 117, 116, 116, 0, 116, 116, 122, 122, 123, 123, 118, 119], 'M': [0, 0, 0, 0, 0, 0, 0, 39, 37, 44, 51, 37, 38, 41, 42, 46, 47, 44, 45, 42, 0, 0, 48, 46, 48, 47, 46, 46, 46, 48, 47, 47, 47, 47, 48, 48, 47, 47, 48, 48], 'Q': [0, 0, 0, 0, 16, 0, 15, 19, 17, 20, 23, 21, 21, 17, 25, 20, 23, 23, 22, 25, 23, 25, 25, 25, 25, 23, 24, 25, 24, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25], 'H': [0, 0, 0, 0, 12, 0, 14, 15, 13, 16, 13, 15, 12, 13, 13, 16, 15, 15, 14, 16, 17, 0, 16, 17, 16, 17, 16, 16, 16, 16, 16, 16, 16, 17, 16, 16, 16, 16, 16, 16]}
    
    for i in range(codeblocks_number_g2[ec_level][version-1]):
        block = list()
        for _ in range(codeblocks_in_g2[ec_level][version-1]):
            block.append(codewords[cw_index])
            cw_index +=1
        groups.append(block)
    return groups

def qr_msg_gen(msg: str, mode: str, version: int, ec_level: str) ->str:
    qr_msg: str
    msg_dummy = qr_msg_treatment(msg, ec_level, version, mode)

    qr_msg = mode + qr_str_size_text(msg_dummy, version, mode) + str_to_bin(msg_dummy, mode)
    
    total_number_of_codewords = {'L': [19, 34, 55, 80, 108, 136, 156, 194, 232, 274, 324, 370, 428, 461, 523, 589, 647, 721, 795, 861, 932, 1006, 1094, 1174, 1276, 1370, 1468, 1531, 1631, 1735, 1843, 1955, 2071, 2191, 2306, 2434, 2566, 2702, 2812, 2956], 'M': [16, 28, 44, 64, 86, 108, 124, 154, 182, 216, 254, 290, 334, 365, 415, 453, 507, 563, 627, 669, 714, 782, 860, 914, 1000, 1062, 1128, 1193, 1267, 1373, 1455, 1541, 1631, 1725, 1812, 1914, 1992, 2102, 2216, 2334], 'Q': [13, 22, 34, 48, 62, 76, 88, 110, 132, 154, 180, 206, 244, 261, 295, 325, 367, 397, 445, 485, 512, 568, 614, 664, 718, 754, 808, 871, 911, 985, 1033, 1115, 1171, 1231, 1286, 1354, 1426, 1502, 1582, 1666], 'H': [9, 16, 26, 36, 46, 60, 66, 86, 100, 122, 140, 158, 180, 197, 223, 253, 283, 313, 341, 385, 406, 442, 464, 514, 538, 596, 628, 661, 701, 745, 793, 845, 901, 961, 986, 1054, 1096, 1142, 1222, 1276]}
    terminator = ''.join('0' for _ in range(min((total_number_of_codewords[ec_level][version-1] * 8) - len(qr_msg), 4)))
    qr_msg += terminator
    
    qr_msg += ''.join('0' for _ in range(total_number_of_codewords[ec_level][version-1] * 8 - len(qr_msg)))
    
    pad_bytes = ['11101100', '00010001']
    qr_msg += ''.join(pad_bytes[i % 2] for i in range((int)(total_number_of_codewords[ec_level][version-1] - len(qr_msg) / 8)))
    
    bin_blocks = list(qr_msg[i*8:i*8+8] for i in range(int(len(qr_msg) / 8)))
    
    GF256 = mgf.GF(2, 8, 285)
    ec_codewords_per_block = {'L': [7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30], 'M': [10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28], 'Q': [13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30], 'H': [17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30]}
    G = ecc_func_geradora_gen(ec_codewords_per_block[ec_level][version-1], GF256)
    
    codeword_groups = get_groups_codewords(bin_blocks,ec_level,version)
    if len(codeword_groups) > 1:
        err_corr_blocks = list()
        for block in codeword_groups:
            a = list(int(block[i], base=2) for i in range(len(block)))
            for _ in range(len(G)-1):
                a.append(0)
            err_corr_blocks.append(mgf.poly_division(a, G, GF256))
        i = 0

        interleaved_codeword_groups = list()
        while len(interleaved_codeword_groups) < total_number_of_codewords[ec_level][version-1]:
            for block in codeword_groups:
                if i >= len(block):
                    continue
                interleaved_codeword_groups.append(block[i])
            i+=1
        
        i = 0
        interleaved_err_corr_blocks = list()
        maximum = 0
        for r in err_corr_blocks:
            maximum += len(r)

        while len(interleaved_err_corr_blocks) < maximum:
            for r in err_corr_blocks:
                if i >= len(r):
                    continue
                interleaved_err_corr_blocks.append(r[i])
            i+=1
        
        final_msg = list(int(interleaved_codeword_groups[i], base=2) for i in range(len(interleaved_codeword_groups)))
        final_msg.extend(interleaved_err_corr_blocks)
        
        for i in range(len(final_msg)):
            final_msg[i] = format(final_msg[i], '08b')
        
        qr_msg = ''.join(final_msg[i] for i in range(len(final_msg)))
        
    else:
        M = list(int(bin_blocks[i], base=2) for i in range(len(bin_blocks)))
        for _ in range(len(G)- 1):
            M.append(0)
        
        R = mgf.poly_division(M, G, GF256)
        
        B = list(format(r, '08b') for r in R)
        
        qr_msg += ''.join(b for b in B)

    remainder_bits = [0, 7, 7, 7, 7, 7, 0, 0, 0, 0, 0, 0, 0, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3, 3, 3, 3, 0, 0, 0, 0, 0, 0]

    qr_msg += ''.join('0' for _ in range(remainder_bits[version-1]))
    return qr_msg

def get_qr_mode(msg: str) -> str:
    if msg.isdigit():
        return '0001'
    alphanumeric_list = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', ' ', '$', '%', '*', '+', '-', '.', '/', ':']
    for i in msg:
        try:
            _ = alphanumeric_list.index(i)
        except ValueError:
            break
    else:
        return '0010'
    for i in msg:
        if ord(i) > 255:
            break
    else:
        return '0100'

    return '1000'

def get_qr_version(msg: str, ec_level: str, mode: str) -> int:
    max_size = list()
    if mode == '0100':
        max_size = {'L': [17, 32, 53, 78, 106, 134, 154, 192, 230, 271, 321, 367, 425, 458, 520, 586, 644, 718, 792, 858, 929, 1003, 1091, 1171, 1273, 1367, 1465, 1528, 1628, 1732, 1840, 1952, 2068, 2188, 2303, 2431, 2563, 2699, 2809, 2953], 'M': [14, 26, 42, 62, 84, 106, 122, 152, 180, 213, 251, 287, 331, 362, 412, 450, 504, 560, 624, 666, 711, 779, 857, 911, 997, 1059, 1125, 1190, 1264, 1370, 1452, 1538, 1628, 1722, 1809, 1911, 1989, 2099, 2213, 2331], 'Q': [11, 20, 32, 46, 60, 74, 86, 108, 130, 151, 177, 203, 241, 258, 292, 322, 364, 394, 442, 482, 509, 565, 611, 661, 715, 751, 805, 868, 908, 982, 1030, 1112, 1168, 1228, 1283, 1351, 1423, 1499, 1579, 1663], 'H': [7, 14, 24, 34, 44, 58, 64, 84, 98, 119, 137, 155, 177, 194, 220, 250, 280, 310, 338, 382, 403, 439, 461, 511, 535, 593, 625, 658, 698, 742, 790, 842, 898, 958, 983, 1051, 1093, 1139, 1219, 1273]}
    elif mode == '0001':
        max_size = {'L': [41, 77, 127, 187, 255, 322, 370, 461, 552, 652, 772, 883, 1022, 1101, 1250, 1408, 1548, 1725, 1903, 2061, 2232, 2409, 2620, 2812, 3057, 3283, 3517, 3669, 3909, 4158, 4417, 4686, 4965, 5253, 5529, 5836, 6153, 6479, 6743, 7089], 'M': [34, 63, 101, 149, 202, 255, 293, 365, 432, 513, 604, 691, 796, 871, 991, 1082, 1212, 1346, 1500, 1600, 1708, 1872, 2059, 2188, 2395, 2544, 2701, 2857, 3035, 3289, 3486, 3693, 3909, 4134, 4343, 4588, 4775, 5039, 5313, 5596], 'Q': [27, 48, 77, 111, 144, 178, 207, 259, 312, 364, 427, 489, 580, 621, 703, 775, 876, 948, 1063, 1159, 1224, 1358, 1468, 1588, 1718, 1804, 1933, 2085, 2181, 2358, 2473, 2670, 2805, 2949, 3081, 3244, 3417, 3599, 3791, 3993], 'H': [17, 34, 58, 82, 106, 139, 154, 202, 235, 288, 331, 374, 427, 468, 530, 602, 674, 746, 813, 919, 969, 1056, 1108, 1228, 1286, 1425, 1501, 1581, 1677, 1782, 1897, 2022, 2157, 2301, 2361, 2524, 2625, 2735, 2927, 3057]}
    elif mode == '0010':
        max_size = {'L': [25, 47, 77, 114, 154, 195, 224, 279, 335, 395, 468, 535, 619, 667, 758, 854, 938, 1046, 1153, 1249, 1352, 1460, 1588, 1704, 1853, 1990, 2132, 2223, 2369, 2520, 2677, 2840, 3009, 3183, 3351, 3537, 3729, 3927, 4087, 4296], 'M': [20, 38, 61, 90, 122, 154, 178, 221, 262, 311, 366, 419, 483, 528, 600, 656, 734, 816, 909, 970, 1035, 1134, 1248, 1326, 1451, 1542, 1637, 1732, 1839, 1994, 2113, 2238, 2369, 2506, 2632, 2780, 2894, 3054, 3220, 3391], 'Q': [16, 29, 47, 67, 87, 108, 125, 157, 189, 221, 259, 296, 352, 376, 426, 470, 531, 574, 644, 702, 742, 823, 890, 963, 1041, 1094, 1172, 1263, 1322, 1429, 1499, 1618, 1700, 1787, 1867, 1966, 2071, 2181, 2298, 2420], 'H': [10, 20, 35, 50, 64, 84, 93, 122, 143, 174, 200, 227, 259, 283, 321, 365, 408, 452, 493, 557, 587, 640, 672, 744, 779, 864, 910, 958, 1016, 1080, 1150, 1226, 1307, 1394, 1431, 1530, 1591, 1658, 1774, 1852]}
    elif mode == '1000':
        max_size = {'L': [10, 20, 32, 48, 65, 82, 95, 118, 141, 167, 198, 226, 262, 282, 320, 361, 397, 442, 488, 528, 572, 618, 672, 721, 784, 842, 902, 940, 1002, 1066, 1132, 1201, 1273, 1347, 1417, 1496, 1577, 1661, 1729, 1817], 'M': [8, 16, 26, 38, 52, 65, 75, 93, 111, 131, 155, 177, 204, 223, 254, 277, 310, 345, 384, 410, 438, 480, 528, 561, 614, 652, 692, 732, 778, 843, 894, 947, 1002, 1060, 1113, 1176, 1224, 1292, 1362, 1435], 'Q': [7, 12, 20, 28, 37, 45, 53, 66, 80, 93, 109, 125, 149, 159, 180, 198, 224, 243, 272, 297, 314, 348, 376, 407, 440, 462, 496, 534, 559, 604, 634, 684, 719, 756, 790, 832, 876, 923, 972, 1024], 'H': [4, 8, 15, 21, 27, 36, 39, 52, 60, 74, 85, 96, 109, 120, 136, 154, 173, 191, 208, 235, 248, 270, 284, 315, 330, 365, 385, 405, 430, 457, 486, 518, 553, 590, 605, 647, 673, 701, 750, 784]}
    
    for size in max_size[ec_level]:
        if size >= len(msg):
            return max_size[ec_level].index(size)+1
    raise ValueError

def get_qr_mask_penalty(qrcode: list[list]):
    qr_size = len(qrcode)
    mask_penalty = 0
    in_row = [0,0]
    in_col = [0,0]
    dark_modules = 0
    for i in range(qr_size):
        for j in range(qr_size):
            # CONDIÇÃO DE PENALIDADE 1
            if qrcode[i][j] == in_row[0]:
                in_row[1] += 1
                if in_row[1] == 5:
                    mask_penalty += 3
                elif in_row[1] > 5:
                    mask_penalty += 1
            else:
                in_row[0] = qrcode[i][j]
                in_row[1] = 1
            
            if qrcode[j][i] == in_col[0]:
                in_col[1] += 1
                if in_col[1] == 5:
                    mask_penalty += 3
                elif in_col[1] > 5:
                    mask_penalty += 1
            else:
                in_col[0] = qrcode[j][i]
                in_col[1] = 1
            # CONDIÇÃO DE PENALIDADE 2
            if i < qr_size-1 and j < qr_size-1:
                if qrcode[i][j] == qrcode[i+1][j] == qrcode[i][j+1] == qrcode[i+1][j+1]:
                    mask_penalty += 3
            # CONDIÇÃO DE PENALIDADE 3
            pat_in_col = ''
            if j < qr_size-11:
                if str(qrcode[i])[j:j+11] == '10111010000' or str(qrcode[i])[j:j+11] == '00001011101':
                    mask_penalty += 40
                for k in range(11):
                    pat_in_col += str(qrcode[j+k][i])
                if pat_in_col == '10111010000' or pat_in_col == '00001011101':
                    mask_penalty += 40
            # CONDIÇÃO DE PENALIDADE 4
            dark_modules += 1 if qrcode[i][j] == 1 else 0
    lesser_greater_5 = [(int)(((dark_modules/(qr_size**2))*100)/5)*5-50,(int)((((dark_modules/(qr_size**2))*100)/5)+1)*5-50] 
    lesser_greater_5[0] *= -1 if lesser_greater_5[0] < 0 else 1
    lesser_greater_5[1] *= -1 if lesser_greater_5[1] < 0 else 1

    mask_penalty += min((int)(lesser_greater_5[0]/5), (int)(lesser_greater_5[1]/5))*10
    
    return mask_penalty

def qr_generate(msg: str, mask_code: int, ec_level: str) -> list[list[int]]:
    mode = get_qr_mode(msg)
    version =  get_qr_version(msg, ec_level, mode)
    qr_msg = qr_msg_gen(msg, mode, version, ec_level)
    
    qrcode = list(list(3 for _ in range((((version-1)*4)+21))) for _ in range((((version-1)*4)+21)))

    # Bem padrão
    set_finder(qrcode)
    set_separators(qrcode)
    set_timing_patterns(qrcode)
    set_alignment_patterns(qrcode,version)
    set_version_pattern(qrcode,version)
    set_dark_module(qrcode)
    set_ec_level(qrcode, ec_level, mask_code)

    # Mensagem
    set_code_msg(qrcode, qr_msg, mask_code)
    
    return qrcode

def get_best_mask(msg: str, ec_level: str) -> int:
    min_mask = 0
    min_mask_penalty = get_qr_mask_penalty(qr_generate(msg,min_mask, ec_level))
    for i in range(1,8):
        if min_mask_penalty > get_qr_mask_penalty(qr_generate(msg,i,ec_level)):
            min_mask = i
    return min_mask

def imagem(qrcode):
        lines = get_qr_ascii(qrcode).splitlines()

        h = len(lines)
        w = len(lines[0])
        scale = 10  # pixels per char

        img = Image.new("L", (w * scale, h * scale), 255)
        draw = ImageDraw.Draw(img)

        for y, line in enumerate(lines):
            for x, ch in enumerate(line):
                if ch == '█':
                    draw.rectangle(
                        [x*scale, y*scale, (x+1)*scale-1, (y+1)*scale-1],
                        fill=0
                    )

        img.save("qrcode.png")
        print("Imagem salva como qrcode.png")

def main():
    msg = 'Meu QR Code funciona!'
    a = QRCode(msg,'H')
    a.qr_image()
    print(a.ascii)
    
if __name__ == "__main__":
    main()