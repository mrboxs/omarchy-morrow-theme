# Loaded after the user's Starship initialization. No second prompt or init.
[[ -o interactive ]] || return
typeset -g _aurelorn_dir=${${(%):-%x}:A:h}
typeset -g _aurelorn_colors="$(<"$_aurelorn_dir/fzf.opts")"
typeset -g _aurelorn_preview="$(<"$_aurelorn_dir/fzf-file.opts")"

# Omarchy's Zsh may not load the fzf bindings. Offer file search on a free
# chord in that case, without sourcing completion or replacing Ctrl-T/R/Alt-C.
_aurelorn_files() {
  emulate -L zsh
  local file selected
  # Command substitution keeps fzf in the foreground process group under ZLE.
  selected=$(FZF_DEFAULT_COMMAND="${FZF_CTRL_T_COMMAND-}" \
    FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS-} ${FZF_CTRL_T_OPTS-}" \
    command fzf --reverse --walker=file,dir,follow,hidden --scheme=path --multi --print0 </dev/tty)
  for file in "${(@0)selected}"; do
    [[ -n $file ]] && LBUFFER+="${(q)file} "
  done
  zle reset-prompt
}
zle -N _aurelorn_files

_aurelorn_environment() {
  emulate -L zsh
  local dir=$_aurelorn_dir profile=off
  if [[ -f $dir/active ]]; then
    profile=starship.toml
    (( COLUMNS && COLUMNS < 76 )) && profile=starship-compact.toml
    [[ ${AURELORN_ASCII:-0} == 1 ]] && profile=starship-ascii.toml
  fi
  [[ $profile != ${_aurelorn_profile-} ]] || return 0
  typeset -g _aurelorn_profile=$profile

  # A child shell can inherit already themed options from a parent or tmux.
  if [[ ${STARSHIP_CONFIG-} == "$dir"/starship*.toml ]]; then
    if [[ -n ${AURELORN_BASE_STARSHIP-} ]]; then
      export STARSHIP_CONFIG=$AURELORN_BASE_STARSHIP
    else
      unset STARSHIP_CONFIG
    fi
    unset AURELORN_BASE_STARSHIP
  fi
  if [[ $profile != off ]]; then
    export AURELORN_BASE_STARSHIP=${STARSHIP_CONFIG-}
    export STARSHIP_CONFIG="$dir/$profile"
  fi

  local lg="$dir/lazygit.yml" personal="${XDG_CONFIG_HOME:-$HOME/.config}/lazygit/config.yml"
  if [[ ,${LG_CONFIG_FILE-}, == *,"$lg",* ]]; then
    local -a files=("${(@s:,:)LG_CONFIG_FILE}")
    files=("${(@)files:#${(b)lg}}")
    export LG_CONFIG_FILE=${(j:,:)files}
    if [[ -z $LG_CONFIG_FILE || $LG_CONFIG_FILE == "${AURELORN_LG_DEFAULT-}" ]]; then
      unset LG_CONFIG_FILE
    fi
    unset AURELORN_LG_DEFAULT
  fi

  if [[ ${FZF_DEFAULT_OPTS-} == *"$_aurelorn_colors"* ]]; then
    export FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS/" $_aurelorn_colors"/}
    [[ -n $FZF_DEFAULT_OPTS ]] || unset FZF_DEFAULT_OPTS
  fi
  if [[ ${FZF_CTRL_T_OPTS-} == *"$_aurelorn_preview"* ]]; then
    export FZF_CTRL_T_OPTS=${FZF_CTRL_T_OPTS/" $_aurelorn_preview"/}
    [[ -n $FZF_CTRL_T_OPTS ]] || unset FZF_CTRL_T_OPTS
  fi
  if [[ $profile == off ]]; then
    if [[ ${AURELORN_TERMINAL_DIR-} == "$dir" ]]; then
      unset AURELORN_TERMINAL_DIR
    fi
    if [[ $(bindkey '^X^T') == *' _aurelorn_files' ]]; then
      bindkey -r '^X^T'
    fi
    return 0
  fi
  if [[ -z ${LG_CONFIG_FILE-} && -r $personal ]]; then
    export LG_CONFIG_FILE=$personal AURELORN_LG_DEFAULT=$personal
  fi
  export LG_CONFIG_FILE="${LG_CONFIG_FILE:+$LG_CONFIG_FILE,}$lg"
  export AURELORN_TERMINAL_DIR=$dir
  export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS-} $_aurelorn_colors"
  local opts="${FZF_CTRL_T_OPTS-} $FZF_DEFAULT_OPTS"
  [[ -f ${FZF_DEFAULT_OPTS_FILE-} ]] && opts+=" $(<"$FZF_DEFAULT_OPTS_FILE")"
  if [[ $opts != *--preview* ]]; then
    export FZF_CTRL_T_OPTS="${FZF_CTRL_T_OPTS-} $_aurelorn_preview"
  fi
  if (( $+commands[fzf] && ! $+widgets[fzf-file-widget] )) &&
      [[ -n ${FZF_CTRL_T_COMMAND-x} && $(bindkey '^X^T') == *' undefined-key' ]]; then
    bindkey '^X^T' _aurelorn_files
  fi
  return 0
}

autoload -Uz add-zsh-hook
add-zsh-hook precmd _aurelorn_environment
_aurelorn_environment
