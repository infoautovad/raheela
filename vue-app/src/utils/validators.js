export function validEmail(value) {
  return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value)
}

export function validPassword(value) {
  return value.length >= 8 && /\d/.test(value)
}
