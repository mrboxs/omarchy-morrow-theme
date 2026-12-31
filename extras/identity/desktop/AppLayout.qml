import QtQuick
import qs.Commons

ArchLayout {
  required property real screenWidth
  required property real characterWidth
  required property int labelHeight

  // Grow the crown more slowly than the labels on a short screen.
  growth: Math.max(0, Math.min(1, (screenHeight - 720) / 720))
  readonly property int footerHeight: Math.round(44 * artScale)
  readonly property int headerSpacing: Math.round(12 * artScale)
  readonly property int labelGap: Math.round(5 * artScale)
  readonly property int labelInset: Style.space(13)

  // Interpolate between the 9 px reference and the original 20 px grid.
  // Round to the nearest whole column at Omarchy's native icon spacing.
  readonly property real zoom: Math.max(0, Math.min(1, (Style.font.baseSize - 9) / (20 - 9)))
  readonly property int contentMargin: Math.round(16 + (51 - 16) * zoom)
  readonly property int preferredWidth: Math.round(7 * 92 + (5 * 195 - 7 * 92) * zoom)
  readonly property int preferredIcon: Math.round(56 * Style.fontScale)
  readonly property int usableWidth: Math.min(preferredWidth, screenWidth - 2 * (contentMargin + Style.space(40)))
  readonly property int minCellWidth: Math.ceil(12 * characterWidth + 2 * labelInset)
  readonly property int columns: Math.max(1, Math.min(7, Math.floor(usableWidth / minCellWidth),
                                                      Math.round(usableWidth / (preferredIcon * 2.2))))
  readonly property int cellWidth: Math.max(1, Math.floor(usableWidth / columns))
  readonly property int cardWidth: frameWidth(columns * cellWidth + contentMargin * 2)

  // Mirror the dock's icon, slot padding and edge gap above the card.
  readonly property int edge: Math.max(top, Math.round(36 * Style.fontScale) + 2 * Style.spacing.md + Style.spacing.xs)
  readonly property int fixedHeight: crown + searchHeight + headerSpacing + footerHeight
  readonly property int usableHeight: screenHeight - edge * 2 - fixedHeight
  readonly property int labelSpace: labelHeight + labelGap + Style.space(6) + 2
  readonly property int preferredRows: Style.font.baseSize <= 12 ? 4 : 3
  readonly property int visibleRows: Math.max(1, Math.min(preferredRows, Math.floor(usableHeight / (labelSpace + 36))))
  readonly property int cellHeight: Math.max(1, Math.min(Math.round(95 * Style.font.baseSize / 9),
                                                       Math.floor(usableHeight / visibleRows)))
  readonly property int cardHeight: fixedHeight + visibleRows * cellHeight
  readonly property int iconSize: Math.max(1, Math.min(preferredIcon, Math.floor(cellWidth * 0.6),
                                                     cellHeight - labelSpace))
  readonly property int cellPadding: Math.max(0, Math.floor((cellHeight - labelHeight - labelGap - iconSize) / 2))
}
