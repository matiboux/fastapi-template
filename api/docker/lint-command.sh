#!/bin/sh
set -e

RUFF_DIR="$HOME/ruff"
RUFF_CACHE_DIR="$RUFF_DIR/.cache"
RUFF_LOGFILE="$RUFF_DIR/ruff.log"

mkdir -p "$RUFF_DIR"
mkdir -p "$RUFF_CACHE_DIR"

export RUFF_CACHE_DIR

# Run Ruff linter
# Print the short report to stdout
ruff check --exit-zero --statistics .
# Save the full report to a log file
ruff check --exit-zero . > "$RUFF_LOGFILE" 2>&1

if [ ! -f "$RUFF_LOGFILE" ]; then
	echo '' >&2
	echo "Failed to find Ruff log file" >&2
	exit 1
fi

# Count violations in Ruff report
LIST_VIOLATIONS="$(grep -E '^\s+-->\s+.+:[0-9]+:[0-9]+\s*$' "$RUFF_LOGFILE" | sed -E 's/^\s+-->\s+(.+):[0-9]+:[0-9]+\s*$/\1/' | sort)"

if [ -z "$LIST_VIOLATIONS" ]; then
	# No violations found
	echo 'All checks passed!'
	NB_REPORTS='0'
	NB_REPORTED_FILES='0'
else
	# Count violations in Ruff report
	NB_REPORTS="$(echo "$LIST_VIOLATIONS" | wc -l)"
	NB_REPORTED_FILES="$(echo "$LIST_VIOLATIONS" | uniq | wc -l)"
fi

# Count Python files in the project
NB_TOTAL_FILES="$(find . -path ./.venv -prune -o -type f -name "*.py" -print | wc -l)"

if [ -n "$RUFF_EXPORT_LOGFILE" ]; then
	# Export the log file if requested
	cp "$RUFF_LOGFILE" "$RUFF_EXPORT_LOGFILE"
	echo ''
	echo "Ruff log file exported to $RUFF_EXPORT_LOGFILE"
fi

# Output summary
echo ''
echo 'Summary of Ruff linting:'
echo " - Number of Python files: $NB_TOTAL_FILES"
echo " - Number of files with violations: $NB_REPORTED_FILES"
echo " - Number of violations: $NB_REPORTS"

# Compute percentage of files with violations
# Use reports instead of reported files to add weight to files with multiple violations
SCORE="$(
	awk \
	-v total="$NB_TOTAL_FILES" \
	-v reports="$NB_REPORTS" \
	'BEGIN {
		if (total == 0) {
			print "100.00"
		} else {
			printf "%.2f", ((total - reports) / total) * 100
		}
	}'
)"

# Output score
echo ''
echo "Lint score: $SCORE %"

# Set SCORE_THRESHOLD if not set (strict by default: any violation fails)
# Lower it to tolerate some violations, e.g. SCORE_THRESHOLD=90
if [ -z "$SCORE_THRESHOLD" ]; then
	SCORE_THRESHOLD='100'
fi

# Fail if score is below threshold
FAILED=$(
	awk \
	-v score="$SCORE" \
	-v threshold="$SCORE_THRESHOLD" \
	'BEGIN {
		print (score < threshold) ? 1 : 0
	}'
)

if [ "$FAILED" = "1" ]; then
	echo '' >&2
	echo "Lint score is below threshold of $SCORE_THRESHOLD % (fail)" >&2
	exit 1
fi

echo '' >&2
echo "Lint score is above threshold of $SCORE_THRESHOLD % (pass)" >&2

# Formatting and type checks are always strict
echo ''
echo '== ruff format --check'
ruff format --check .

echo ''
echo '== ty check'
ty check

exit 0
