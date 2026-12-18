
#!/bin/bash

cd -- "$(dirname -- "$0")" || exit 1

while true; do
    clear
    echo "================================"
    echo "       PROJECT NEXUS V2.0"
    echo "    CYBER DEFENSE COMMAND"
    echo "================================"
    echo ""
    echo "1. Capture network snapshot"
    echo "2. View security history"
    echo "3. Compare network changes"
    echo "4. Create file baseline"
    echo "5. Check file integrity"
    echo "6. System information"
    echo "0. Exit NEXUS"
    echo ""
    read -r -p "Select operation: " choice

    case "$choice" in
        1) python3 phantom.py snapshot ;;
        2) python3 phantom.py history ;;
        3) python3 phantom.py compare ;;
        4)
            read -r -p "Replace baseline? [y/N]: " confirm
            if [[ "$confirm" == "y" ]]; then
                python3 ghostprint.py baseline
            fi
            ;;
        5) python3 ghostprint.py check ;;
        6) uname -a; uptime; df -h / ;;
        0) echo "NEXUS offline."; exit 0 ;;
        *) echo "Invalid selection." ;;
    esac

    echo ""
    read -r -p "Press Enter to continue..."
done
