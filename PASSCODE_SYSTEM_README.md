# Passcode Protection System for Student Marks

## Overview
The School Management System now includes a passcode protection system for editing student marks. This ensures that only authorized personnel can add, edit, or delete student marks.

## Features
- **Add Marks Protection**: Requires passcode to add new student marks
- **Edit Marks Protection**: Requires passcode to edit existing student marks  
- **Delete Marks Protection**: Requires passcode to delete student marks
- **Configurable Passcode**: Easy to change the passcode via environment variables

## Default Configuration
- **Default Passcode**: `admin555`
- **Environment Variable**: `MARKS_EDIT_PASSCODE`

## How to Change the Passcode

### Method 1: Environment Variable (Recommended)
1. Create a `.env` file in the project root directory
2. Add the following line:
   ```
   MARKS_EDIT_PASSCODE=your_secure_passcode_here
   ```
3. Restart the application

### Method 2: Direct Code Modification
1. Open `app.py`
2. Find the line: `MARKS_EDIT_PASSCODE = os.environ.get('MARKS_EDIT_PASSCODE', 'admin555')`
3. Change `'admin555'` to your desired passcode
4. Restart the application

## Security Features
- **Password Field**: Passcode input is masked for security
- **Server-Side Validation**: All passcode verification happens on the server
- **Error Messages**: Clear feedback when passcode is incorrect
- **Required Field**: Passcode is mandatory for all marks operations

## User Interface
- **Visual Indicators**: Lock icons and warning messages indicate security requirements
- **Clear Instructions**: Users are informed that a passcode is required
- **Consistent Design**: Passcode fields are styled consistently across all forms

## Testing the System
Run the test script to verify the passcode system:
```bash
python test_passcode_system.py
```

## Security Best Practices
1. **Use a Strong Passcode**: Choose a passcode that's difficult to guess
2. **Keep it Secret**: Don't share the passcode with unauthorized users
3. **Change Regularly**: Update the passcode periodically
4. **Secure Storage**: Keep the `.env` file secure and don't commit it to version control

## Troubleshooting
- **"Invalid passcode" Error**: Check that you're entering the correct passcode
- **Passcode Not Working**: Ensure the application has been restarted after changing the passcode
- **Environment Variable Not Loading**: Make sure the `.env` file is in the correct location and properly formatted

## Technical Details
- **Backend**: Flask with server-side passcode verification
- **Frontend**: Bootstrap forms with JavaScript validation
- **Security**: Passcode comparison is done server-side to prevent client-side bypassing
- **Error Handling**: Graceful error messages and form validation

