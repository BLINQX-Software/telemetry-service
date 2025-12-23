"""Code volume analyzer using pygount for SLOC analysis."""

import subprocess
from typing import List, Dict, Any
from pathlib import Path
from pygount import SourceAnalysis, SourceScanner
from utils import log_info, log_error, log_warning


class CodeVolumeAnalyzer:
    """Analyze code volume using pygount."""
    
    def analyze_paths(self, paths: List[str], reporting_month: str) -> List[Dict[str, Any]]:
        """
        Analyze code volume for given paths.
        
        Args:
            paths: List of directory paths to analyze
            reporting_month: Reporting month in YYYY-MM format
            
        Returns:
            List of code volume records
        """
        volume_data = []
        
        for path in paths:
            path_obj = Path(path)
            
            if not path_obj.exists():
                log_warning(f"Path does not exist: {path}")
                continue
            
            try:
                log_info(f"Analyzing code volume for {path}")

                # Use pygount to analyze the directory
                scanner = SourceScanner([str(path_obj)])

                total_code = 0
                total_files = 0
                total_skipped = 0
                total_analyzed = 0
                total_other = 0
                language_stats = {}
                state_counts = {}  # Track different states

                # Directories to skip (common non-source directories)
                # These should be skipped when they appear as directory names in the path
                skip_dir_patterns = [
                    'node_modules',
                    '.git',
                    '__pycache__',
                    '.pytest_cache',
                    '.mypy_cache',
                    '.tox',
                    'htmlcov',
                ]

                # Sample files for debugging (first 5 analyzed, first 5 skipped)
                sample_analyzed = []
                sample_skipped = []
                sample_states = []  # Sample files with their states

                for source_path in scanner.source_paths():
                    try:
                        # source_path is a PathData object, extract the actual path string
                        file_path = source_path.source_path if hasattr(source_path, 'source_path') else str(source_path)

                        # Skip files in excluded directories
                        # Only check if the file is directly inside one of these directories
                        file_path_obj = Path(file_path)
                        should_skip = False

                        # Get the relative path from the base path
                        try:
                            rel_path = file_path_obj.relative_to(path_obj)
                            # Check if any part of the relative path matches skip patterns
                            for part in rel_path.parts[:-1]:  # Exclude the filename itself
                                if part in skip_dir_patterns:
                                    should_skip = True
                                    break
                        except ValueError:
                            # File is not relative to base path, analyze it
                            pass

                        if should_skip:
                            total_skipped += 1
                            if len(sample_skipped) < 5:
                                try:
                                    sample_skipped.append(str(file_path_obj.relative_to(path_obj)))
                                except:
                                    sample_skipped.append(file_path_obj.name)
                            continue

                        analysis = SourceAnalysis.from_file(file_path, "pygount", encoding='utf-8')
                        total_analyzed += 1

                        # Track states for debugging
                        state_str = str(analysis.state)
                        state_counts[state_str] = state_counts.get(state_str, 0) + 1

                        # Collect sample states
                        if len(sample_states) < 10:
                            try:
                                rel_name = str(file_path_obj.relative_to(path_obj))
                            except:
                                rel_name = file_path_obj.name
                            sample_states.append(f"{rel_name} [{state_str}]")

                        # Check if analysis was successful
                        # State can be either a string 'analyzed' or enum SourceState.analyzed
                        # Convert to string for comparison
                        state_str_lower = str(analysis.state).lower()
                        if ('analyzed' in state_str_lower) and analysis.code_count is not None:
                            total_code += analysis.code_count
                            total_files += 1

                            if len(sample_analyzed) < 5:
                                try:
                                    sample_analyzed.append(str(file_path_obj.relative_to(path_obj)))
                                except:
                                    sample_analyzed.append(file_path_obj.name)

                            # Track by language
                            lang = analysis.language
                            if lang not in language_stats:
                                language_stats[lang] = {
                                    'code': 0,
                                    'files': 0,
                                    'comments': 0,
                                    'blank': 0
                                }

                            language_stats[lang]['code'] += analysis.code_count
                            language_stats[lang]['files'] += 1
                            language_stats[lang]['comments'] += analysis.documentation_count
                            language_stats[lang]['blank'] += analysis.empty_count
                        else:
                            total_other += 1

                    except Exception as e:
                        # Only log warnings for actual errors, skip binary/empty files silently
                        if 'file_path' in locals() and not any(x in str(e).lower() for x in ['binary', 'empty', 'state']):
                            log_warning(f"Could not analyze {file_path}: {str(e)}")
                        continue
                
                # Create summary record
                volume_record = {
                    "period": reporting_month,
                    "path": str(path_obj),
                    "total_lines_of_code": total_code,
                    "total_files": total_files,
                    "languages": language_stats
                }
                
                volume_data.append(volume_record)

                # Log results with debug info
                log_info(f"Analysis summary for {path}:")
                log_info(f"  - Total files analyzed: {total_analyzed}")
                log_info(f"  - Files with code: {total_files}")
                log_info(f"  - Files skipped (excluded dirs): {total_skipped}")
                log_info(f"  - Other files (binary/empty): {total_other}")
                log_info(f"  - Total lines of code: {total_code}")

                # Show state breakdown
                if state_counts:
                    log_info(f"  - File states: {dict(state_counts)}")

                # Show sample files with states
                if sample_states:
                    log_info(f"  - Sample files with states:")
                    for sample in sample_states[:5]:
                        log_info(f"      {sample}")

                if sample_analyzed:
                    log_info(f"  - Sample analyzed files: {', '.join(sample_analyzed[:3])}")
                if sample_skipped:
                    log_info(f"  - Sample skipped files: {', '.join(sample_skipped[:3])}")

                if total_files > 0:
                    if language_stats:
                        top_languages = sorted(language_stats.items(), key=lambda x: x[1]['code'], reverse=True)[:3]
                        lang_summary = ", ".join([f"{lang}: {stats['code']} lines" for lang, stats in top_languages])
                        log_info(f"  - Top languages: {lang_summary}")
                else:
                    log_warning(f"No source code files found in {path} - check if path is correct")

            except Exception as e:
                log_error(f"Error analyzing code volume for {path}: {str(e)}")
        
        return volume_data
    
    def analyze_git_diff(self, repo_path: str, since: str, until: str) -> Dict[str, Any]:
        """
        Analyze code changes using git diff for a specific period.
        
        Args:
            repo_path: Path to git repository
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format
            
        Returns:
            Dictionary with lines added/modified/deleted
        """
        try:
            log_info(f"Analyzing git diff for {repo_path} from {since} to {until}")
            
            # Get git log with numstat
            cmd = [
                'git', '-C', repo_path, 'log',
                f'--since={since}',
                f'--until={until}',
                '--numstat',
                '--pretty=format:'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            total_added = 0
            total_deleted = 0
            
            for line in result.stdout.strip().split('\n'):
                if line.strip():
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        try:
                            added = int(parts[0]) if parts[0] != '-' else 0
                            deleted = int(parts[1]) if parts[1] != '-' else 0
                            total_added += added
                            total_deleted += deleted
                        except ValueError:
                            continue
            
            diff_data = {
                "repository": repo_path,
                "lines_added": total_added,
                "lines_deleted": total_deleted,
                "net_change": total_added - total_deleted
            }
            
            log_info(f"Git diff analysis: +{total_added} -{total_deleted} lines")
            return diff_data
            
        except subprocess.CalledProcessError as e:
            log_error(f"Error running git diff: {str(e)}")
            return {}
        except Exception as e:
            log_error(f"Error analyzing git diff: {str(e)}")
            return {}

