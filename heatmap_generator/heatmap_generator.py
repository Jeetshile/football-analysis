import numpy as np
import cv2
import matplotlib.pyplot as plt
import os
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patches as patches

class HeatmapGenerator:
    # In the __init__ method:
    
    # Update the field drawing and heatmap generation methods
    
    def __init__(self, field_dimensions=(1280, 720)):
        """
        Initialize the heatmap generator with field dimensions
        
        Args:
            field_dimensions: Tuple of (width, height) for the field
        """
        self.field_width, self.field_height = field_dimensions
        self.output_dir = 'output_heatmaps'
        
        # Create output directory if it doesn't exist
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
        # Define custom colormaps for teams with more vibrant colors like in the example
        self.team_colormaps = {
            1: self._create_custom_cmap('team1', [
                (0, 0, 0, 0),        # Transparent for no activity
                (0, 1, 0, 0.3),      # Green for low activity
                (1, 1, 0, 0.6),      # Yellow for medium activity
                (1, 0.5, 0, 0.8),    # Orange for high activity
                (1, 0, 0, 0.9)       # Red for very high activity
            ]),
            2: self._create_custom_cmap('team2', [
                (0, 0, 0, 0),        # Transparent for no activity
                (0, 1, 0, 0.3),      # Green for low activity
                (1, 1, 0, 0.6),      # Yellow for medium activity
                (1, 0.5, 0, 0.8),    # Orange for high activity
                (1, 0, 0, 0.9)       # Red for very high activity
            ])
        }
        
        # Create a more professional football heatmap colormap
        self.heatmap_cmap = self._create_custom_cmap('football_heatmap', [
            (0, 0, 0, 0),      # Transparent for no activity
            (0, 1, 0, 0.3),    # Green for low activity
            (1, 1, 0, 0.6),    # Yellow for medium activity
            (1, 0.5, 0, 0.8),  # Orange for high activity
            (1, 0, 0, 0.9)     # Red for very high activity
        ])
    
    def _create_custom_cmap(self, name, color_list):
        """Create a custom colormap with transparency"""
        return LinearSegmentedColormap.from_list(name, color_list)
    
    def _draw_football_field(self, ax):
        """Draw a football field on the given axes with grass texture"""
        # Create grass texture background
        # Use a green color gradient for grass effect
        rect = patches.Rectangle((0, 0), self.field_width, self.field_height, 
                                linewidth=0, edgecolor='none', facecolor='#1e6e25', alpha=1.0)
        ax.add_patch(rect)
        
        # Add field pattern (stripes)
        num_stripes = 20
        stripe_width = self.field_width / num_stripes
        for i in range(num_stripes):
            if i % 2 == 0:
                continue  # Skip every other stripe for alternating pattern
            stripe = patches.Rectangle((i * stripe_width, 0), stripe_width, self.field_height,
                                      linewidth=0, facecolor='#175e1f', alpha=0.3)
            ax.add_patch(stripe)
        
        # Field lines - adjust based on your field dimensions
        # Center line
        ax.plot([self.field_width/2, self.field_width/2], [0, self.field_height], 'white', linewidth=2, alpha=1.0)
        
        # Center circle
        center_circle = patches.Circle((self.field_width/2, self.field_height/2), 
                                      radius=self.field_height/10, 
                                      fill=False, edgecolor='white', linewidth=2, alpha=1.0)
        ax.add_patch(center_circle)
        
        # Center spot
        center_spot = patches.Circle((self.field_width/2, self.field_height/2), 
                                   radius=self.field_height/100, 
                                   fill=True, edgecolor='white', facecolor='white', alpha=1.0)
        ax.add_patch(center_spot)
        
        # Penalty areas
        penalty_width = self.field_width * 0.16
        penalty_height = self.field_height * 0.5
        penalty_y_offset = (self.field_height - penalty_height) / 2
        
        # Left penalty area
        left_penalty = patches.Rectangle((0, penalty_y_offset), 
                                        penalty_width, penalty_height, 
                                        linewidth=2, edgecolor='white', facecolor='none', alpha=1.0)
        ax.add_patch(left_penalty)
        
        # Right penalty area
        right_penalty = patches.Rectangle((self.field_width - penalty_width, penalty_y_offset), 
                                         penalty_width, penalty_height, 
                                         linewidth=2, edgecolor='white', facecolor='none', alpha=1.0)
        ax.add_patch(right_penalty)
        
        # Goal areas
        goal_width = self.field_width * 0.05
        goal_height = self.field_height * 0.3
        goal_y_offset = (self.field_height - goal_height) / 2
        
        # Left goal area
        left_goal = patches.Rectangle((0, goal_y_offset), 
                                     goal_width, goal_height, 
                                     linewidth=2, edgecolor='white', facecolor='none', alpha=1.0)
        ax.add_patch(left_goal)
        
        # Right goal area
        right_goal = patches.Rectangle((self.field_width - goal_width, goal_y_offset), 
                                      goal_width, goal_height, 
                                      linewidth=2, edgecolor='white', facecolor='none', alpha=1.0)
        ax.add_patch(right_goal)
        
        # Penalty spots
        left_pen_spot = patches.Circle((penalty_width * 0.7, self.field_height/2), 
                                      radius=self.field_height/100, 
                                      fill=True, edgecolor='white', facecolor='white', alpha=1.0)
        ax.add_patch(left_pen_spot)
        
        right_pen_spot = patches.Circle((self.field_width - penalty_width * 0.7, self.field_height/2), 
                                       radius=self.field_height/100, 
                                       fill=True, edgecolor='white', facecolor='white', alpha=1.0)
        ax.add_patch(right_pen_spot)
        
        # Corner arcs
        corner_radius = self.field_height * 0.03
        
        # Top-left corner
        top_left = patches.Arc((0, 0), 2*corner_radius, 2*corner_radius, 
                              theta1=0, theta2=90, linewidth=2, edgecolor='white', alpha=1.0)
        ax.add_patch(top_left)
        
        # Bottom-left corner
        bottom_left = patches.Arc((0, self.field_height), 2*corner_radius, 2*corner_radius, 
                                 theta1=270, theta2=360, linewidth=2, edgecolor='white', alpha=1.0)
        ax.add_patch(bottom_left)
        
        # Top-right corner
        top_right = patches.Arc((self.field_width, 0), 2*corner_radius, 2*corner_radius, 
                              theta1=90, theta2=180, linewidth=2, edgecolor='white', alpha=1.0)
        ax.add_patch(top_right)
        
        # Bottom-right corner
        bottom_right = patches.Arc((self.field_width, self.field_height), 2*corner_radius, 2*corner_radius, 
                                 theta1=180, theta2=270, linewidth=2, edgecolor='white', alpha=1.0)
        ax.add_patch(bottom_right)
    
    def generate_player_heatmap(self, tracks, player_id):
        """
        Generate a heatmap for a specific player
        
        Args:
            tracks: Dictionary containing player tracking data
            player_id: ID of the player to generate heatmap for
            
        Returns:
            Path to the saved heatmap image
        """
        # Create a blank heatmap
        heatmap = np.zeros((self.field_height, self.field_width))
        
        # Get player team
        player_team = None
        player_positions = []
        
        # Extract player positions across all frames
        for frame_num, player_track in enumerate(tracks['players']):
            if player_id in player_track:
                track = player_track[player_id]
                if 'transformed_position' in track:
                    x, y = track['transformed_position']
                    # Ensure position is within field boundaries
                    if 0 <= x < self.field_width and 0 <= y < self.field_height:
                        player_positions.append((int(x), int(y)))
                        
                # Get player team if not already set
                if player_team is None and 'team' in track:
                    player_team = track['team']
        
        # If no positions found, return None
        if not player_positions:
            return None
            
        # Add points to heatmap
        for x, y in player_positions:
            # Create a small Gaussian blob at each position
            y_idx, x_idx = int(y), int(x)
            radius = 25  # Increase the radius of influence
            y_min, y_max = max(0, y_idx-radius), min(self.field_height, y_idx+radius)
            x_min, x_max = max(0, x_idx-radius), min(self.field_width, x_idx+radius)
            
            for i in range(y_min, y_max):
                for j in range(x_min, x_max):
                    # Calculate distance from center
                    dist = np.sqrt((i-y_idx)**2 + (j-x_idx)**2)
                    if dist <= radius:
                        # Add weighted value based on distance from center
                        weight = np.exp(-(dist**2)/(2*(radius/2.5)**2))
                        heatmap[i, j] += weight
        
        # Apply Gaussian blur to create smooth heatmap
        heatmap = cv2.GaussianBlur(heatmap, (51, 51), 0)
        
        # Normalize heatmap - add check to prevent division by zero
        max_value = np.max(heatmap)
        if max_value > 0:  # Only normalize if max value is positive
            heatmap = heatmap / max_value
        
        # Create a figure with a transparent background
        fig, ax = plt.subplots(figsize=(12, 8), facecolor='black')
        ax.set_facecolor('black')
        
        # Draw the football field
        self._draw_football_field(ax)
        
        # Choose colormap based on team
        cmap = self.heatmap_cmap  # Use the default heatmap colormap for players
        
        # Plot heatmap with higher alpha for better visibility
        im = ax.imshow(heatmap, cmap=cmap, alpha=0.7, origin='upper')
        
        # Set title and labels with better styling
        player_team_name = f"Team {player_team}" if player_team else "Unknown Team"
        ax.set_title(f'Player #{player_id} Movement Heatmap ({player_team_name})', 
                    color='white', fontsize=14, fontweight='bold', pad=20)
        
        # Remove axis ticks and labels
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel('')
        ax.set_ylabel('')
        
        # Remove spines
        for spine in ax.spines.values():
            spine.set_visible(False)
        
        # Add colorbar with custom styling
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Movement Intensity', color='white', fontsize=12)
        cbar.ax.yaxis.set_tick_params(color='white')
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='white')
        
        # Tight layout
        plt.tight_layout()
        
        # Save figure with higher quality
        output_path = os.path.join(self.output_dir, f'player_{player_id}_heatmap.png')
        plt.savefig(output_path, bbox_inches='tight', dpi=200, facecolor='black')
        plt.close()
        
        return output_path
    
    def generate_team_heatmap(self, tracks, team_id):
        # Create a blank heatmap
        heatmap = np.zeros((self.field_height, self.field_width))
        
        # Get all player IDs for this team
        team_player_ids = set()
        
        # First pass: identify all players in the team
        for frame_num, player_track in enumerate(tracks['players']):
            for player_id, track in player_track.items():
                if track.get('team') == team_id:
                    team_player_ids.add(player_id)
        
        # If no players found for this team, return None
        if not team_player_ids:
            print(f"No players found for team {team_id}")
            return None
        
        print(f"Found {len(team_player_ids)} players for team {team_id}")
        
        # Second pass: add all positions to the heatmap with MUCH higher intensity
        position_count = 0
        for frame_num, player_track in enumerate(tracks['players']):
            for player_id in team_player_ids:
                if player_id in player_track:
                    track = player_track[player_id]
                    # Try to get position data from any available source
                    position = None
                    if 'transformed_position' in track:
                        position = track['transformed_position']
                    elif 'adjusted_position' in track:
                        position = track['adjusted_position']
                    elif 'position' in track:
                        position = track['position']
                    elif 'bbox' in track:
                        # If only bbox is available, use the center of the bbox
                        x1, y1, x2, y2 = track['bbox']
                        position = ((x1 + x2) / 2, (y1 + y2) / 2)
                    
                    if position:
                        x, y = position
                        # Ensure position is within field boundaries
                        if 0 <= x < self.field_width and 0 <= y < self.field_height:
                            position_count += 1
                            # Use a larger area of influence for each position
                            y_idx, x_idx = int(y), int(x)
                            radius = 40  # Larger radius for more visibility
                            y_min, y_max = max(0, y_idx-radius), min(self.field_height, y_idx+radius)
                            x_min, x_max = max(0, x_idx-radius), min(self.field_width, x_idx+radius)
                            
                            for i in range(y_min, y_max):
                                for j in range(x_min, x_max):
                                    # Calculate distance from center
                                    dist = np.sqrt((i-y_idx)**2 + (j-x_idx)**2)
                                    if dist <= radius:
                                        # Add weighted value with MUCH higher intensity (10x)
                                        weight = 10.0 * np.exp(-(dist**2)/(2*(radius/2.5)**2))
                                        heatmap[i, j] += weight
        
        print(f"Processed {position_count} positions for team {team_id}")
        
        if position_count == 0:
            print(f"No valid positions found for team {team_id}")
            return None
        
        # Apply Gaussian blur with larger kernel for smoother heatmap
        heatmap = cv2.GaussianBlur(heatmap, (61, 61), 0)
        
        # Normalize heatmap - add check to prevent division by zero
        max_value = np.max(heatmap)
        print(f"Max heatmap value before normalization: {max_value}")
        
        if max_value > 0:  # Only normalize if max value is positive
            heatmap = heatmap / max_value
        
        # Create a figure with a transparent background
        fig, ax = plt.subplots(figsize=(12, 8), facecolor='black')
        ax.set_facecolor('#1e6e25')  # Dark green background
        
        # Draw the football field
        self._draw_football_field(ax)
        
        # Use a more vibrant colormap that will be more visible
        # 'hot' colormap: black->red->yellow->white
        cmap = plt.cm.hot
        
        # Plot heatmap with higher alpha for better visibility
        im = ax.imshow(heatmap, cmap=cmap, alpha=0.8, origin='upper', vmin=0.0, vmax=1.0)
        
        # Set title and labels with better styling
        ax.set_title(f'Team {team_id} Movement Heatmap', 
                    color='white', fontsize=16, fontweight='bold', pad=20)
        
        # Remove axis ticks and labels
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel('')
        ax.set_ylabel('')
        
        # Remove spines
        for spine in ax.spines.values():
            spine.set_visible(False)
        
        # Add colorbar with custom styling
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('Movement Intensity', color='white', fontsize=12)
        cbar.ax.yaxis.set_tick_params(color='white')
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='white')
        
        # Add team player count
        ax.text(0.02, 0.02, f'Players: {len(team_player_ids)}', 
               transform=ax.transAxes, color='white', fontsize=12,
               bbox=dict(facecolor='black', alpha=0.7, edgecolor='none', pad=5))
        
        # Tight layout
        plt.tight_layout()
        
        # Save figure with higher quality
        output_path = os.path.join(self.output_dir, f'team_{team_id}_heatmap.png')
        plt.savefig(output_path, bbox_inches='tight', dpi=200, facecolor='black')
        plt.close()
        
        return output_path
    
    def generate_all_heatmaps(self, tracks):
        """
        Generate heatmaps for all teams and top players
        
        Args:
            tracks: Dictionary containing player tracking data
            
        Returns:
            Dictionary with paths to all generated heatmaps
        """
        heatmap_paths = {
            'teams': {},
            'players': {}
        }
        
        # Generate team heatmaps
        for team_id in [1, 2]:
            team_path = self.generate_team_heatmap(tracks, team_id)
            if team_path:
                heatmap_paths['teams'][team_id] = team_path
        
        # Find top players by distance covered
        player_stats = {}
        for frame_num, player_track in enumerate(tracks['players']):
            for player_id, track in player_track.items():
                if frame_num == len(tracks['players']) - 1:  # Last frame has final distance
                    if 'distance' in track and 'team' in track:
                        player_stats[player_id] = {
                            'distance': track['distance'],
                            'team': track['team']
                        }
        
        # Sort players by distance and get top 3 from each team
        team1_players = sorted([
            (pid, stats) for pid, stats in player_stats.items() 
            if stats['team'] == 1
        ], key=lambda x: x[1]['distance'], reverse=True)[:3]
        
        team2_players = sorted([
            (pid, stats) for pid, stats in player_stats.items() 
            if stats['team'] == 2
        ], key=lambda x: x[1]['distance'], reverse=True)[:3]
        
        # Generate heatmaps for top players
        for player_id, _ in team1_players + team2_players:
            player_path = self.generate_player_heatmap(tracks, player_id)
            if player_path:
                heatmap_paths['players'][player_id] = player_path
        
        return heatmap_paths