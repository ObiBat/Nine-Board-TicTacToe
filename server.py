from flask import Flask, request, jsonify, send_from_directory
import subprocess
import threading
import json
import time
import os
import random

app = Flask(__name__, static_folder='static')

game_process = None
process_lock = threading.Lock()
game_mode = 'pve' # 'pvp' or 'pve'

def start_game_process():
    global game_process
    if game_process:
        game_process.terminate()
        try:
            game_process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            game_process.kill()

    # Run the game with --api flag
    game_process = subprocess.Popen(
        ['./game', '--api'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=0  # Unbuffered
    )

    # Read initial lines until we see JSON
    return read_state()

def read_state():
    """Reads lines from stdout until a valid JSON line is found."""
    if not game_process:
        return None

    while True:
        line = game_process.stdout.readline()
        if not line:
            return None # Process died

        line = line.strip()
        if line.startswith('{') and line.endswith('}'):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
        # Ignore other lines (welcome text)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/start', methods=['POST'])
def start_game():
    global game_mode
    data = request.json or {}
    game_mode = data.get('mode', 'pve')

    with process_lock:
        state = start_game_process()
        return jsonify(state)

@app.route('/api/move', methods=['POST'])
def make_move():
    data = request.json
    r = data.get('row')
    c = data.get('col')

    with process_lock:
        if not game_process or game_process.poll() is not None:
            return jsonify({'error': 'Game not running'}), 400

        # Send move
        command = f"MOVE {r} {c}\n"
        try:
            game_process.stdin.write(command)
            game_process.stdin.flush()
        except BrokenPipeError:
            return jsonify({'error': 'Game crashed'}), 500

        state = read_state()

        # If PvE and it's AI turn (Player -1), make AI move
        if game_mode == 'pve' and state and state['currentPlayer'] == -1 and state['status'] == 0:
            # Simple AI: Pick random valid move

            # Determine active board
            ax, ay = state['activeBoard']

            # Logic to handle full board redirection (mirroring C++ logic effectively)
            # The C++ code updates activeBoard to a valid one if the target was full.
            # So we can trust state['activeBoard'].

            # Grid is state['boards'][ax][ay] -> 3x3 array
            sub_board = state['boards'][ax][ay]
            valid_moves = []
            for r in range(3):
                for c in range(3):
                    if sub_board[r][c] == 0:
                        valid_moves.append((r, c))

            if valid_moves:
                mr, mc = random.choice(valid_moves)
                # Send computer move
                time.sleep(0.5) # Fake thinking time
                command = f"MOVE {mr} {mc}\n"
                game_process.stdin.write(command)
                game_process.stdin.flush()

                # Read new state after computer move
                state = read_state()

        return jsonify(state)

@app.route('/api/reset', methods=['POST'])
def reset_game():
    # Full reset involves restarting the process or sending RESET command.
    # Sending RESET is faster.
    with process_lock:
        if not game_process:
             return start_game()

        # If we change mode, we might need to restart.
        # But let's assume mode persists or client calls start for mode change.
        game_process.stdin.write("RESET\n")
        game_process.stdin.flush()
        state = read_state()
        return jsonify(state)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
