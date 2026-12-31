The job the kit wrote is the whole of what to do: its instructions, its material, and the
exact shape of the answer. Do that job, write the answer and nothing else to the file the
job names, and run `churchkit do SERMON STEP` again for the kit to check it.

## answering.answer

Use only what is in the material. Where the job asks for something the material does not
show, hand back `null` for it. If the kit says "Refused", read the reasons, correct the
answer and run the step again.

## Check

There is nothing to sign in to. Run `churchkit next`: if it prints, you can read the
church's repository and run its commands, which is all this way needs.
