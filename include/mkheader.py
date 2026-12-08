for name in ("cert", "key"):
    data = open(name + ".der", "rb").read()
    with open(name + ".h", "w") as f:
        f.write("unsigned char " + name + "_der[] = {\n")
        f.write(",".join("0x%02x" % b for b in data))
        f.write("\n};\nunsigned int " + name + "_der_len = " + str(len(data)) + ";\n")
