from smartcard.System import readers
from smartcard.scard import *
from smartcard.util import toHexString

def list_readers():
    rlist = readers()
    if not rlist:
        print("❌ No smart card readers found!")
        return []
    print("\n📡 Available Readers:")
    for i, r in enumerate(rlist):
        print(f"[{i}] {r}")
    return rlist

def connect_reader(reader_name):
    try:
        # Establish context
        hresult, hcontext = SCardEstablishContext(SCARD_SCOPE_USER)
        if hresult != SCARD_S_SUCCESS:
            raise Exception("Failed to establish context: " + SCardGetErrorMessage(hresult))

        # Connect to the reader
        hresult, hcard, protocol = SCardConnect(
            hcontext,
            reader_name,
            SCARD_SHARE_SHARED,
            SCARD_PROTOCOL_T0 | SCARD_PROTOCOL_T1
        )
        if hresult != SCARD_S_SUCCESS:
            raise Exception("Failed to connect: " + SCardGetErrorMessage(hresult))

        print("\nConnected to:", reader_name)

        # Get ATR
        hresult, atr = SCardGetAttrib(hcard, SCARD_ATTR_ATR_STRING)
        if hresult == SCARD_S_SUCCESS:
            print("ATR:", toHexString(atr))
        else:
            print("Unable to get ATR:", SCardGetErrorMessage(hresult))

        return hcontext, hcard, protocol
    except Exception as e:
        print("Error:", e)
        return None, None, None

def send_apdu(hcard, apdu_str, protocol):
    try:
        apdu = [int(x, 16) for x in apdu_str.strip().split()]
        if protocol == SCARD_PROTOCOL_T1:
            result, response = SCardTransmit(hcard, SCARD_PCI_T1, apdu)
        else:
            result, response = SCardTransmit(hcard, SCARD_PCI_T0, apdu)

        print("Response:", toHexString(response))
    except Exception as e:
        print("Error sending APDU:", e)

def main():
    print("=== 🧠 SIM Explorer (Console Edition) ===")
    rlist = list_readers()
    if not rlist:
        return

    idx = int(input("\nSelect Reader Index: "))
    reader_name = str(rlist[idx])

    hcontext, hcard, proto = connect_reader(reader_name)
    if not hcard:
        return

    print("   Type 'exit' to quit.\n")

    while True:
        cmd = input("APDU > ").strip()
        if cmd.lower() in ["exit", "quit"]:
            break
        if cmd:
            send_apdu(hcard, cmd, proto)

    # Cleanup
    SCardDisconnect(hcard, SCARD_UNPOWER_CARD)
    SCardReleaseContext(hcontext)
    print("\n🔌 Disconnected.")

if __name__ == "__main__":
    main()
