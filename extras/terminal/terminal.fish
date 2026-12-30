# Loaded after THPM. Preserve its colors and user flags when leaving Morrow.
status is-interactive; or return
set -g __morrow_dir (path dirname (path resolve (status filename)))
set -g __morrow_colors (string collect < "$__morrow_dir/fzf.opts")
set -g __morrow_files (string collect < "$__morrow_dir/fzf-file.opts")

function __morrow_fzf --on-event fish_prompt
    set -l active 0
    test -f "$__morrow_dir/active"; and set active 1
    test "$active" = "$__morrow_state"; and return 0
    set -g __morrow_state $active
    if test $active = 0; and test "$MORROW_TERMINAL_DIR" != "$__morrow_dir"
        return 0
    end
    set -l opts (string replace -- " $__morrow_colors" "" "$FZF_DEFAULT_OPTS" | string collect)
    set -l files (string replace -- " $__morrow_files" "" "$FZF_CTRL_T_OPTS" | string collect)
    if test $active = 1
        set -gx MORROW_TERMINAL_DIR "$__morrow_dir"
        set -l defaults
        if test -f "$FZF_DEFAULT_OPTS_FILE"
            set defaults (string collect < "$FZF_DEFAULT_OPTS_FILE")
        end
        if not string match -q -- '*--preview*' "$opts $files $defaults"
            set files "$files $__morrow_files"
        end
        set opts "$opts $__morrow_colors"
    else if test "$MORROW_TERMINAL_DIR" = "$__morrow_dir"
        set -e MORROW_TERMINAL_DIR
    end
    set -gx FZF_DEFAULT_OPTS "$opts"
    set -gx FZF_CTRL_T_OPTS "$files"
end
__morrow_fzf
