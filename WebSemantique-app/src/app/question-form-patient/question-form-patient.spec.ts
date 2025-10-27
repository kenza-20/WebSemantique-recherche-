import { ComponentFixture, TestBed } from '@angular/core/testing';

import { QuestionFormPatient } from './question-form-patient';

describe('QuestionFormPatient', () => {
  let component: QuestionFormPatient;
  let fixture: ComponentFixture<QuestionFormPatient>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [QuestionFormPatient]
    })
    .compileComponents();

    fixture = TestBed.createComponent(QuestionFormPatient);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
