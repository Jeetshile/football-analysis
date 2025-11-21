from utils import read_video, save_video
from trackers import Tracker
import cv2
import numpy as np
from team_assigner import TeamAssigner
from player_ball_assigner import PlayerBallAssigner
from camera_movement_estimator import CameraMovementEstimator
from view_transformer import ViewTransformer
from speed_and_distance_estimator import SpeedAndDistance_Estimator
import json
from datetime import datetime


# Add this import at the top with other imports
from json import JSONEncoder


class NumpyEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NumpyEncoder, self).default(obj)


# Add this import with other imports
from heatmap_generator import HeatmapGenerator


# Update the update_documentation_metrics function to include heatmap paths
def update_documentation_metrics(tracks, team_ball_control, heatmap_paths=None):
    # Calculate player statistics
    player_stats = {}
    max_speed = 0
    max_speed_player = None
    total_distance = {}
    
    for frame_num, player_track in enumerate(tracks['players']):
        for player_id, track in player_track.items():
            # Convert NumPy int64 to Python int for JSON serialization
            player_id_key = int(player_id) if hasattr(player_id, 'item') else player_id
            
            if player_id_key not in player_stats:
                player_stats[player_id_key] = {
                    'team': track.get('team', 0),
                    'max_speed': 0,
                    'total_distance': 0,
                    'possession_count': 0
                }
            
            # Update max speed
            speed = track.get('speed', 0)
            if speed > player_stats[player_id_key]['max_speed']:
                player_stats[player_id_key]['max_speed'] = speed
                
            # Check if this player has the highest speed overall
            if speed > max_speed:
                max_speed = speed
                max_speed_player = player_id_key
                
            # Count possession
            if track.get('has_ball', False):
                player_stats[player_id_key]['possession_count'] += 1
                
            # Get final distance for each player
            if frame_num == len(tracks['players']) - 1:
                player_stats[player_id_key]['total_distance'] = track.get('distance', 0)
    
    # Calculate team statistics
    team1_players = [p for p, stats in player_stats.items() if stats['team'] == 1]
    team2_players = [p for p, stats in player_stats.items() if stats['team'] == 2]
    
    # Convert NumPy values to Python native types
    team1_possession = float((team_ball_control == 1).sum()) / len(team_ball_control) * 100
    team2_possession = float((team_ball_control == 2).sum()) / len(team_ball_control) * 100
    
    # Create metrics dictionary with all values as Python native types
    metrics = {
        "last_run": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_frames": int(len(team_ball_control)),
        "team1_possession": f"{team1_possession:.2f}%",
        "team2_possession": f"{team2_possession:.2f}%",
        "max_speed_player": str(max_speed_player),
        "max_speed_value": f"{max_speed:.2f} km/h",
        "player_stats": player_stats,
        "team1_player_count": len(team1_players),
        "team2_player_count": len(team2_players),
        "total_players_tracked": len(player_stats)
    }
    
    # Add heatmap paths to metrics if available
    if heatmap_paths:
        metrics["heatmap_paths"] = heatmap_paths
    
    # Save metrics to JSON file
    with open('docs_data.json', 'w') as f:
        json.dump(metrics, f, cls=NumpyEncoder)


# In the main function, add heatmap generation before updating documentation
def main():
    # Read Video
    video_frames = read_video('input_videos/08fd33_4.mp4')

    # Initialize Tracker
    tracker = Tracker('models/best.pt')

    tracks = tracker.get_object_tracks(video_frames,
                                       read_from_stub=True,
                                       stub_path='stubs/track_stubs.pkl')
    # Get object positions 
    tracker.add_position_to_tracks(tracks)

    # camera movement estimator
    camera_movement_estimator = CameraMovementEstimator(video_frames[0])
    camera_movement_per_frame = camera_movement_estimator.get_camera_movement(video_frames,
                                                                                read_from_stub=True,
                                                                                stub_path='stubs/camera_movement_stub.pkl')
    camera_movement_estimator.add_adjust_positions_to_tracks(tracks,camera_movement_per_frame)


    # View Transformer
    view_transformer = ViewTransformer()
    view_transformer.add_transformed_position_to_tracks(tracks)
    
    # Check if transformed positions were added, if not, use adjusted positions as fallback
    transformed_positions_found = False
    for frame_num, player_track in enumerate(tracks['players']):
        for player_id, track in player_track.items():
            if 'transformed_position' in track:
                transformed_positions_found = True
                break
        if transformed_positions_found:
            break
    
    if not transformed_positions_found:
        print("WARNING: No transformed positions found. Using adjusted positions as fallback.")
        for frame_num, player_track in enumerate(tracks['players']):
            for player_id, track in player_track.items():
                if 'adjusted_position' in track:
                    tracks['players'][frame_num][player_id]['transformed_position'] = track['adjusted_position']
                elif 'position' in track:
                    tracks['players'][frame_num][player_id]['transformed_position'] = track['position']
    
    # Interpolate Ball Positions
    tracks["ball"] = tracker.interpolate_ball_positions(tracks["ball"])

    # Speed and distance estimator
    speed_and_distance_estimator = SpeedAndDistance_Estimator()
    speed_and_distance_estimator.add_speed_and_distance_to_tracks(tracks)

    # Assign Player Teams
    team_assigner = TeamAssigner()
    team_assigner.assign_team_color(video_frames[0], 
                                    tracks['players'][0])
    
    for frame_num, player_track in enumerate(tracks['players']):
        for player_id, track in player_track.items():
            team = team_assigner.get_player_team(video_frames[frame_num],   
                                                 track['bbox'],
                                                 player_id)
            tracks['players'][frame_num][player_id]['team'] = team 
            tracks['players'][frame_num][player_id]['team_color'] = team_assigner.team_colors[team]

    
    # Assign Ball Aquisition
    player_assigner = PlayerBallAssigner()
    team_ball_control = []
    for frame_num, player_track in enumerate(tracks['players']):
        ball_bbox = tracks['ball'][frame_num][1]['bbox']
        assigned_player = player_assigner.assign_ball_to_player(player_track, ball_bbox)
    
        if assigned_player != -1:
            tracks['players'][frame_num][assigned_player]['has_ball'] = True
            team_ball_control.append(tracks['players'][frame_num][assigned_player]['team'])
        else:
            # Handle the case where it's the first frame and no player has the ball
            if len(team_ball_control) == 0:
                team_ball_control.append(0)  # Use 0 to indicate no team has possession
            else:
                team_ball_control.append(team_ball_control[-1])
    team_ball_control = np.array(team_ball_control)


    # Draw output 
    ## Draw object Tracks
    output_video_frames = tracker.draw_annotations(video_frames, tracks,team_ball_control)

    ## Draw Camera movement
    output_video_frames = camera_movement_estimator.draw_camera_movement(output_video_frames,camera_movement_per_frame)

    ## Draw Speed and Distance
    speed_and_distance_estimator.draw_speed_and_distance(output_video_frames,tracks)

    # Save video
    save_video(output_video_frames, 'output_videos/output_video.avi')
    
    # Check if tracking data contains valid positions
    position_check = False
    position_count = 0
    
    print("\n--- Checking tracking data for valid positions ---")
    for frame_num, player_track in enumerate(tracks['players']):
        for player_id, track in player_track.items():
            if 'transformed_position' in track:
                position_check = True
                position_count += 1
                if position_count <= 5:  # Print first 5 positions only to avoid flooding console
                    print(f"Sample position data: Player {player_id}, Frame {frame_num}, Position: {track['transformed_position']}")
    
    print(f"Total positions found: {position_count}")
    
    if not position_check:
        print("WARNING: No transformed position data found in tracks. Heatmaps may be empty.")
    
    # Generate heatmaps before updating documentation
    print("\n--- Generating heatmaps ---")
    heatmap_generator = HeatmapGenerator()
    heatmap_paths = heatmap_generator.generate_all_heatmaps(tracks)
    
    if heatmap_paths and len(heatmap_paths.get('teams', {})) > 0:
        print(f"Successfully generated {len(heatmap_paths.get('teams', {}))} team heatmaps")
        for team_id, path in heatmap_paths.get('teams', {}).items():
            print(f"Team {team_id} heatmap: {path}")
    else:
        print("WARNING: No team heatmaps were generated")
    
    # Update documentation with heatmaps
    update_documentation_metrics(tracks, team_ball_control, heatmap_paths)
    
    # Update HTML with results
    try:
        from update_html import update_html_with_results
        update_html_with_results()
        print("HTML documentation updated successfully.")
    except Exception as e:
        print(f"Error updating HTML documentation: {e}")

if __name__ == '__main__':
    main()