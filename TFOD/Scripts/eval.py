import os
import shutil
import subprocess
import re
import sys
import time
import argparse

def duplicate_checkpoint_file(checkpoint_file_path):
    shutil.copy2(checkpoint_file_path, f'{checkpoint_file_path}_backup')
    print(f"Checkpoint file duplicated to {checkpoint_file_path}_backup")

def restore_checkpoint_file(checkpoint_file_path):
    shutil.copy2(f'{checkpoint_file_path}_backup', checkpoint_file_path)
    os.remove(f'{checkpoint_file_path}_backup')
    print(f"Checkpoint file restored from {checkpoint_file_path}_backup")

def get_available_checkpoints(checkpoint_file_contents):
    checkpoints = []
    for line in checkpoint_file_contents:
        if 'all_model_checkpoint_paths' in line:
            numbers = re.findall(r'\d+', line)
            checkpoints.append(int(numbers[0]))
    return checkpoints

def update_checkpoint_file(checkpoint_file_contents, checkpoint_file_path, checkpoint_no):
    for i, line in enumerate(checkpoint_file_contents):
        if 'model_checkpoint_path' in line:
            checkpoint_file_contents[i] = re.sub(r'\d+', str(checkpoint_no), line)
            break
    else:
        raise ValueError('model_checkpoint_path not found in checkpoint file')
    
    with open(checkpoint_file_path, 'w') as file:
        file.writelines(checkpoint_file_contents)
    print(f"Checkpoint updated to {checkpoint_no}")

def init(script_path: str, model_dir: str, pipeline_config_path: str, checkpoint_dir: str, start_from: int):
    # Define the script arguments
    script_args = [
        f'--model_dir="{model_dir}"',
        f'--pipeline_config_path="{pipeline_config_path}"',
        f'--checkpoint_dir="{checkpoint_dir}"',
        f'--eval_timeout=10'
    ]
    checkpoint_file_path = f'{checkpoint_dir}/checkpoint'

    keyword = 'INFO:tensorflow:Found new checkpoint at'

    # Define the terminal command to execute
    command = ['bash', '-c', f'python {script_path} {" ".join(script_args)}']
    
    # Duplicate the checkpoint file to create a backup before starting the evaluation process
    duplicate_checkpoint_file(checkpoint_file_path)
    
    # Execute the evaluation script with the provided command and keyword, starting from the specified checkpoint
    try:
        execute(command, keyword, checkpoint_file_path, start_from)
        restore_checkpoint_file(checkpoint_file_path)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        restore_checkpoint_file(checkpoint_file_path)
        sys.exit(1)

def execute(command, keyword, checkpoint_file_path, current_checkpoint):
    
    with open(checkpoint_file_path, 'r') as file:
            checkpoint_file_contents = file.readlines()

    if not checkpoint_file_contents:
        raise ValueError('Could not read contents from checkpoint file')

    checkpoint_numbers = get_available_checkpoints(checkpoint_file_contents)

    if not checkpoint_numbers:
        raise ValueError('Could not get all available all_model_checkpoint_paths')

    max_checkpoint_number = checkpoint_numbers[-1]
    
    if current_checkpoint > max_checkpoint_number:
        raise ValueError('The checkpoint number provided is greater than the maximum available checkpoint number')

    update_checkpoint_file(checkpoint_file_contents, checkpoint_file_path, current_checkpoint)
    
    print(f"Executing Evaluation script with command:\n{' '.join(command)}")

    # Start the bash process (Combine stdout and stderr)
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    try:
        # Read and print lines from and stdout in real-time
        while True:
            # Read a line from stdout
            line = process.stdout.readline().strip()

            if line:
                print(line)
                process.stdout.flush()
                
                # Check if the keyword is present in stdout
                if keyword in line and current_checkpoint + 1 <= max_checkpoint_number:
                    current_checkpoint += 1
                    time.sleep(2)
                    update_checkpoint_file(checkpoint_file_contents, checkpoint_file_path, current_checkpoint)
            
            # Check if the process has completed
            if process.poll() is not None:
                return_code = process.returncode
                if return_code != 0:
                    raise subprocess.CalledProcessError(return_code, command)
                print(f"Bash command exited with return code {return_code}")
                return

    except subprocess.TimeoutExpired:
        print("Process timed out and was killed.")
        raise


# This script runs the TensorFlow Object Detection (TFOD) evaluation on the checkpoint files present.
# Usage:
# python eval.py --script_path <path_to_model_main_tf2.py> --model_dir <path_to_model_dir> --pipeline_config_path <path_to_pipeline_config> --checkpoint_dir <path_to_checkpoint_dir> --start_from <checkpoint_number>
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run TFOD eval on the checkpoint files present.")
    parser.add_argument("--script_path", type=str, required=True, help='Path to the model_main_tf2.py script.')
    parser.add_argument("--model_dir", type=str, required=True, help='Path to output model directory where event and checkpoint files will be written.')
    parser.add_argument("--pipeline_config_path", type=str, required=True, help='Path to pipeline config file.')
    parser.add_argument("--checkpoint_dir", type=str, required=True, help="Path to directory holding a checkpoint.")
    parser.add_argument("--start_from", type=int, required=True, help="The checkpoint to start from.")
    args = parser.parse_args()
    init(args.script_path, args.model_dir, args.pipeline_config_path, args.checkpoint_dir, int(args.start_from))