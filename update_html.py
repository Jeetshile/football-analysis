import json
import os

def update_html_with_results():
    # Check if docs_data.json exists
    if not os.path.exists('docs_data.json'):
        print("No analysis data found. Run main.py first.")
        return
    
    # Load the metrics data
    with open('docs_data.json', 'r') as f:
        metrics = json.load(f)
    
    # Create HTML content for results
    results_html = f"""
    <div class="section">
        <h2>Latest Analysis Results</h2>
        
        <div class="output-section">
            <h3>Match Overview</h3>
            <div class="metric">
                <strong>Analysis Date:</strong> {metrics['last_run']}
            </div>
            <div class="metric">
                <strong>Total Frames Analyzed:</strong> {metrics['total_frames']}
            </div>
            <div class="metric">
                <strong>Total Players Tracked:</strong> {metrics['total_players_tracked']}
            </div>
        </div>
        
        <div class="output-section">
            <h3>Team Statistics</h3>
            <div class="visualization">
                <h4>Team Composition</h4>
                <div class="metric">
                    <strong>Team 1 Players:</strong> {metrics['team1_player_count']}
                </div>
                <div class="metric">
                    <strong>Team 2 Players:</strong> {metrics['team2_player_count']}
                </div>
            </div>
            
            <div class="visualization">
                <h4>Ball Possession</h4>
                <div class="metric">
                    <strong>Team 1:</strong> {metrics['team1_possession']}
                </div>
                <div class="metric">
                    <strong>Team 2:</strong> {metrics['team2_possession']}
                </div>
            </div>
        </div>
        
        <div class="output-section">
            <h3>Player Highlights</h3>
            <div class="metric">
                <strong>Fastest Player:</strong> Player #{metrics['max_speed_player']} ({metrics['max_speed_value']})
            </div>
            
            <h4>Top Players by Team</h4>
            <table class="stats-table">
                <tr>
                    <th>Player ID</th>
                    <th>Team</th>
                    <th>Max Speed (km/h)</th>
                    <th>Distance (m)</th>
                    <th>Ball Possession Count</th>
                </tr>
    """
    
    # Add top 5 players sorted by max speed
    sorted_players = sorted(metrics['player_stats'].items(), 
                           key=lambda x: x[1]['max_speed'], 
                           reverse=True)[:5]
    
    for player_id, stats in sorted_players:
        results_html += f"""
                <tr>
                    <td>{player_id}</td>
                    <td>{stats['team']}</td>
                    <td>{stats['max_speed']:.2f}</td>
                    <td>{stats['total_distance']:.2f}</td>
                    <td>{stats['possession_count']}</td>
                </tr>
        """
    
    results_html += """
            </table>
        </div>
    """
    
    # Add heatmap section if available
    if 'heatmap_paths' in metrics:
        # Team heatmaps
        results_html += """
        <div class="output-section">
            <h3>Movement Heatmaps</h3>
            <div class="visualization">
                <h4>Team Movement Analysis</h4>
        """
        
        # Add team heatmaps
        if 'teams' in metrics['heatmap_paths']:
            for team_id, path in metrics['heatmap_paths']['teams'].items():
                # Convert path to relative for HTML
                rel_path = path.replace('\\', '/')
                results_html += f"""
                <div class="heatmap-container">
                    <h5>Team {team_id} Movement Heatmap</h5>
                    <img src="{rel_path}" alt="Team {team_id} Heatmap" class="heatmap-image">
                </div>
                """
        
        # Add player heatmaps
        results_html += """
            </div>
            
            <div class="visualization">
                <h4>Top Player Movement Analysis</h4>
        """
        
        if 'players' in metrics['heatmap_paths']:
            # Group players by team
            team1_players = {}
            team2_players = {}
            
            for player_id, path in metrics['heatmap_paths']['players'].items():
                # Find player team
                player_team = None
                for pid, stats in metrics['player_stats'].items():
                    if str(pid) == str(player_id):
                        player_team = stats['team']
                        break
                
                # Convert path to relative for HTML
                rel_path = path.replace('\\', '/')
                
                if player_team == 1:
                    team1_players[player_id] = rel_path
                elif player_team == 2:
                    team2_players[player_id] = rel_path
            
            # Add team 1 players
            if team1_players:
                results_html += f"""
                <div class="team-heatmaps">
                    <h5>Team 1 Top Players</h5>
                    <div class="heatmap-grid">
                """
                
                for player_id, path in team1_players.items():
                    results_html += f"""
                    <div class="heatmap-item">
                        <h6>Player #{player_id}</h6>
                        <img src="{path}" alt="Player {player_id} Heatmap" class="heatmap-image">
                    </div>
                    """
                
                results_html += """
                    </div>
                </div>
                """
            
            # Add team 2 players
            if team2_players:
                results_html += f"""
                <div class="team-heatmaps">
                    <h5>Team 2 Top Players</h5>
                    <div class="heatmap-grid">
                """
                
                for player_id, path in team2_players.items():
                    results_html += f"""
                    <div class="heatmap-item">
                        <h6>Player #{player_id}</h6>
                        <img src="{path}" alt="Player {player_id} Heatmap" class="heatmap-image">
                    </div>
                    """
                
                results_html += """
                    </div>
                </div>
                """
        
        results_html += """
            </div>
        </div>
        """
    
    results_html += """
    </div>
    """
    
    # Read the current HTML file
    with open('documentation.html', 'r') as f:
        html_content = f.read()
    
    # Check if results section already exists and replace it, or add it before the closing body tag
    if "Latest Analysis Results" in html_content:
        # Replace existing results section
        start_index = html_content.find('<div class="section">\n        <h2>Latest Analysis Results</h2>')
        end_index = html_content.find('</div>\n    </div>\n', start_index) + 12
        html_content = html_content[:start_index] + results_html + html_content[end_index:]
    else:
        # Add results section before closing body tag
        html_content = html_content.replace('</body>', results_html + '\n</body>')
    
    # Add CSS for heatmaps
    css_for_heatmaps = """
        .heatmap-container {
            margin: 20px 0;
            text-align: center;
        }
        .heatmap-image {
            max-width: 100%;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .heatmap-grid {
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 15px;
            margin-top: 10px;
        }
        .heatmap-item {
            flex: 0 0 30%;
            min-width: 250px;
            text-align: center;
            margin-bottom: 15px;
        }
        .team-heatmaps {
            margin: 20px 0;
            padding: 15px;
            background-color: #f9f9f9;
            border-radius: 8px;
        }
    """
    
    if ".heatmap-container" not in html_content:
        html_content = html_content.replace('</style>', css_for_heatmaps + '\n    </style>')
    
    # Add CSS for the table
    css_for_table = """
        .stats-table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        .stats-table th, .stats-table td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: center;
        }
        .stats-table th {
            background-color: #f2f2f2;
            font-weight: bold;
        }
        .stats-table tr:nth-child(even) {
            background-color: #f9f9f9;
        }
    """
    
    if ".stats-table" not in html_content:
        html_content = html_content.replace('</style>', css_for_table + '\n    </style>')
    
    # Write the updated HTML file
    with open('documentation.html', 'w') as f:
        f.write(html_content)
    
    print("HTML documentation updated with latest analysis results.")

if __name__ == "__main__":
    update_html_with_results()