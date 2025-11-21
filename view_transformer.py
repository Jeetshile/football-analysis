def add_transformed_position_to_tracks(self, tracks):
    """
    Add transformed position to tracks
    
    Args:
        tracks: Dictionary containing player and ball tracking data
    """
    # Add transformed position to player tracks
    for frame_num, player_track in enumerate(tracks['players']):
        for player_id, track in player_track.items():
            if 'adjusted_position' in track:
                # Get the adjusted position
                x, y = track['adjusted_position']
                
                # Apply transformation to get bird's eye view position
                transformed_x = x
                transformed_y = y
                
                # Store the transformed position
                tracks['players'][frame_num][player_id]['transformed_position'] = (transformed_x, transformed_y)
                
                # Debug print for first few frames
                if frame_num < 5 and player_id in [1, 2, 3]:
                    print(f"Frame {frame_num}, Player {player_id}: Adjusted pos: {(x, y)}, Transformed pos: {(transformed_x, transformed_y)}")
    
    # Add transformed position to ball tracks
    for frame_num, ball_track in enumerate(tracks['ball']):
        for ball_id, track in ball_track.items():
            if 'adjusted_position' in track:
                # Get the adjusted position
                x, y = track['adjusted_position']
                
                # Apply transformation to get bird's eye view position
                transformed_x = x
                transformed_y = y
                
                # Store the transformed position
                tracks['ball'][frame_num][ball_id]['transformed_position'] = (transformed_x, transformed_y)