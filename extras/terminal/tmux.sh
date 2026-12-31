#!/usr/bin/env bash
# Called once by tmux.conf and once per theme switch. No process runs at refresh time.
set -euo pipefail

# During tmux.conf there is a server but no session yet. -N also makes a
# desktop theme switch a no-op when tmux isn't running.
position=$(tmux -N display-message -p '#{O/gs:#{?#{==:#{option_name},status-position},#{option_value},}}' 2>/dev/null) || exit 0
[[ $position == top || $position == bottom ]] || exit 0

active=false
[[ -f $(dirname -- "$0")/active ]] && active=true

# Save each global value on the server itself. A session may have its own
# override, so read the global table rather than the client's effective value.
# Native -F expansion also keeps user strings out of the command parser.
style() {
  local scope=$1 key=$2 value=$3
  local original="@morrow-original-$key" applied="@morrow-applied-$key"
  local current="#{O/g$scope:#{?#{==:#{option_name},$key},#{option_value},}}"

  if $active; then
    # On a config reload the user may have changed the underlying value.
    printf '%s\n' "if-shell -F '#{!=:$current,#{$applied}}' {
  set-option -gF $original '$current'
}
set-option -g $key '$value'
set-option -gF $applied '$current'"
  else
    # Preserve edits made after activation, including per-session overrides.
    printf '%s\n' "if-shell -F '#{&&:#{$applied},#{==:$current,#{$applied}}}' {
  set-option -gF $key '#{$original}'
}
set-option -guq $applied
set-option -guq $original"
  fi
}

# Only the rendered label changes. Numeric indexes, key bindings, automatic
# window names and renumbering stay under the control of the user's config.
roman=(0 I II III IV V VI VII VIII IX X)
index='#{window_index}'
for ((i=10; i>=1; --i)); do
  index="#{?#{==:#{window_index},$i},${roman[i]},$index}"
done
width='#{?client_width,#{client_width},#{window_width}}'
small="#{e|<:$width,90}"
session="#{?$small,#{=8:session_name},#{=18:session_name}}"
name="#{?$small,#{=5:window_name},#{=14:window_name}}"
modes='#{?pane_in_mode,COPY ,}#{?client_prefix,PREFIX ,}#{?window_zoomed_flag,ZOOM ,}'
host="#{?$small,,#{=16:host_short} }"

# In tmux styles, #D expands to the pane ID and #F to window flags.
# Lowercase hex keeps the colours literal even after format expansion.
{
  style s status-position top
  style s status-style 'bg=#2e2542,fg=#ede6f2'
  style s status-left-length 30
  style s status-right-length 50
  style s status-left "#[bg=#bf9bff,fg=#1f1a2f,bold] $session #[default] "
  style s status-right "#[fg=#ffe2a7,bold]$modes#[fg=#bfb4d0,nobold]$host"
  style w window-status-format " $index $name "
  style w window-status-current-format " $index $name "
  style w window-status-style 'fg=#bfb4d0'
  style w window-status-current-style 'fg=#ffe2a7,bg=#483562,bold'
  style w pane-border-style 'fg=#a68acd'
  style w pane-active-border-style 'fg=#bf9bff'
  style w mode-style 'bg=#483562,fg=#ffe2a7'
  style s message-style 'bg=#2e2542,fg=#ede6f2'
  style s message-command-style 'bg=#2e2542,fg=#ffe2a7'
  style w clock-mode-colour '#bf9bff'
} | tmux -N source-file -
