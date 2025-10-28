import { ComponentFixture, TestBed } from '@angular/core/testing';

import { QuestionFormExam } from './question-form-exam';

describe('QuestionFormExam', () => {
  let component: QuestionFormExam;
  let fixture: ComponentFixture<QuestionFormExam>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [QuestionFormExam]
    })
    .compileComponents();

    fixture = TestBed.createComponent(QuestionFormExam);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
