# Loaded after THPM. Preserve its colors and user flags when leaving Aurelorn.
status is-interactive; or return
set -g __aurelorn_dir (path dirname (path resolve (status filename)))
set -g __aurelorn_colors (string collect < "$__aurelorn_dir/fzf.opts")
set -g __aurelorn_files (string collect < "$__aurelorn_dir/fzf-file.opts")

function __aurelorn_fzf --on-event fish_prompt
    set -l active 0
    test -f "$__aurelorn_dir/active"; and set active 1
    test "$active" = "$__aurelorn_state"; and return 0
    set -g __aurelorn_state $active
    set -l opts (string replace -- " $__aurelorn_colors" "" "$FZF_DEFAULT_OPTS" | string collect)
    set -l files (string replace -- " $__aurelorn_files" "" "$FZF_CTRL_T_OPTS" | string collect)
    if test $active = 1
        set -gx AURELORN_TERMINAL_DIR "$__aurelorn_dir"
        set -l defaults
        if test -f "$FZF_DEFAULT_OPTS_FILE"
            set defaults (string collect < "$FZF_DEFAULT_OPTS_FILE")
        end
        if not string match -q -- '*--preview*' "$opts $files $defaults"
            set files "$files $__aurelorn_files"
        end
        set opts "$opts $__aurelorn_colors"
    else if test "$AURELORN_TERMINAL_DIR" = "$__aurelorn_dir"
        set -e AURELORN_TERMINAL_DIR
    end
    set -gx FZF_DEFAULT_OPTS "$opts"
    set -gx FZF_CTRL_T_OPTS "$files"
end
__aurelorn_fzf
