# Loaded after the user's Starship initialization. No second prompt or init.
[[ -o interactive ]] || return
typeset -g _morrow_dir=${${(%):-%x}:A:h}
typeset -g _morrow_colors="$(<"$_morrow_dir/fzf.opts")"
typeset -g _morrow_preview="$(<"$_morrow_dir/fzf-file.opts")"

# Omarchy's Zsh may not load the fzf bindings. Offer file search on a free
# chord in that case, without sourcing completion or replacing Ctrl-T/R/Alt-C.
_morrow_files() {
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
zle -N _morrow_files

_morrow_environment() {
  emulate -L zsh
  local dir=$_morrow_dir profile=off
  if [[ -f $dir/active ]]; then
    profile=starship.toml
    (( COLUMNS && COLUMNS < 76 )) && profile=starship-compact.toml
    [[ ${MORROW_ASCII:-0} == 1 ]] && profile=starship-ascii.toml
    local leaf=${PWD:t} label limit=28 ellipsis=…
    [[ $profile == starship-ascii.toml ]] && ellipsis=...
    if [[ $profile != starship.toml ]]; then
      label=$leaf
      # Leave room for a branch, two Git counts, a runtime and a failed command.
      (( COLUMNS > 0 && COLUMNS < 60 )) && limit=$(( COLUMNS - 42 ))
      (( limit > 16 )) && limit=16
      (( limit < 5 + ${#ellipsis} )) && limit=$(( 5 + ${#ellipsis} ))
    else
      label=${PWD:h:t}/$leaf
      (( COLUMNS >= 76 && COLUMNS < 86 )) && limit=$(( COLUMNS - 58 ))
    fi
    if [[ $PWD != "$HOME" && ${#label} -gt $limit ]]; then
      profile=${profile%.toml}-short.toml
      if (( ${#leaf} + ${#ellipsis} < limit )); then
        export MORROW_SHORT_PATH="$ellipsis/$leaf"
      else
        export MORROW_SHORT_PATH="$ellipsis${leaf: -$((limit - ${#ellipsis}))}"
      fi
      [[ -w $PWD ]] || export MORROW_SHORT_PATH+=" ro"
    else
      unset MORROW_SHORT_PATH
    fi
  fi
  [[ $profile != ${_morrow_profile-} ]] || return 0
  typeset -g _morrow_profile=$profile
  # An inactive integration must leave another theme's FZF flags alone.
  if [[ $profile == off && ${MORROW_TERMINAL_DIR-} != "$dir" ]]; then
    return 0
  fi

  # A child shell can inherit already themed options from a parent or tmux.
  if [[ ${STARSHIP_CONFIG-} == "$dir"/starship*.toml ]]; then
    if [[ -n ${MORROW_BASE_STARSHIP-} ]]; then
      export STARSHIP_CONFIG=$MORROW_BASE_STARSHIP
    else
      unset STARSHIP_CONFIG
    fi
    unset MORROW_BASE_STARSHIP
  fi
  if [[ $profile != off ]]; then
    export MORROW_BASE_STARSHIP=${STARSHIP_CONFIG-}
    export STARSHIP_CONFIG="$dir/$profile"
  fi

  local lg="$dir/lazygit.yml" personal="${XDG_CONFIG_HOME:-$HOME/.config}/lazygit/config.yml"
  if [[ ,${LG_CONFIG_FILE-}, == *,"$lg",* ]]; then
    local -a files=("${(@s:,:)LG_CONFIG_FILE}")
    files=("${(@)files:#${(b)lg}}")
    export LG_CONFIG_FILE=${(j:,:)files}
    if [[ -z $LG_CONFIG_FILE || $LG_CONFIG_FILE == "${MORROW_LG_DEFAULT-}" ]]; then
      unset LG_CONFIG_FILE
    fi
    unset MORROW_LG_DEFAULT
  fi

  if [[ ${FZF_DEFAULT_OPTS-} == *"$_morrow_colors"* ]]; then
    export FZF_DEFAULT_OPTS=${FZF_DEFAULT_OPTS/" $_morrow_colors"/}
    [[ -n $FZF_DEFAULT_OPTS ]] || unset FZF_DEFAULT_OPTS
  fi
  if [[ ${FZF_CTRL_T_OPTS-} == *"$_morrow_preview"* ]]; then
    export FZF_CTRL_T_OPTS=${FZF_CTRL_T_OPTS/" $_morrow_preview"/}
    [[ -n $FZF_CTRL_T_OPTS ]] || unset FZF_CTRL_T_OPTS
  fi
  if [[ $profile == off ]]; then
    unset MORROW_SHORT_PATH
    if [[ ${MORROW_TERMINAL_DIR-} == "$dir" ]]; then
      unset MORROW_TERMINAL_DIR
    fi
    if [[ $(bindkey '^X^T') == *' _morrow_files' ]]; then
      bindkey -r '^X^T'
    fi
    return 0
  fi
  if [[ -z ${LG_CONFIG_FILE-} && -r $personal ]]; then
    export LG_CONFIG_FILE=$personal MORROW_LG_DEFAULT=$personal
  fi
  export LG_CONFIG_FILE="${LG_CONFIG_FILE:+$LG_CONFIG_FILE,}$lg"
  export MORROW_TERMINAL_DIR=$dir
  export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS-} $_morrow_colors"
  local opts="${FZF_CTRL_T_OPTS-} $FZF_DEFAULT_OPTS"
  [[ -f ${FZF_DEFAULT_OPTS_FILE-} ]] && opts+=" $(<"$FZF_DEFAULT_OPTS_FILE")"
  if [[ $opts != *--preview* ]]; then
    export FZF_CTRL_T_OPTS="${FZF_CTRL_T_OPTS-} $_morrow_preview"
  fi
  if (( $+commands[fzf] && ! $+widgets[fzf-file-widget] )) &&
      [[ -n ${FZF_CTRL_T_COMMAND-x} && $(bindkey '^X^T') == *' undefined-key' ]]; then
    bindkey '^X^T' _morrow_files
  fi
  return 0
}

autoload -Uz add-zsh-hook
# Release our environment before any incoming prompt records its base config.
# Apply at the end, after the outgoing prompt has released its own overrides.
_morrow_leave() {
  if [[ ! -f $_morrow_dir/active && ${MORROW_TERMINAL_DIR-} == "$_morrow_dir" ]]; then
    _morrow_environment
  fi
}
typeset -ga precmd_functions
precmd_functions=(_morrow_leave ${precmd_functions:#_morrow_leave})
add-zsh-hook precmd _morrow_environment
_morrow_environment
